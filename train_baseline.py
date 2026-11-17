# Initial machine learning attempt on mlds3
# Using a standard Random Forest Regressor combined with One-Hot Encoding 
# for  16 categorical variables (tillage, cover crops, crop rotation, etc.) 
# and evaluated using 5-Fold GroupKFold (grouped by sitecode to ensure the model 
# is tested on entirely unseen farms, preventing spatial data leakage)

# Mean Absolute Error (MAE): (intuitive)
# The average absolute distance between what the model predicted and the actual target_b_soc_diff

# Root Mean Squared Error (RMSE): (penalizes large errors)
# Similar to MAE, but it squares the errors before averaging and taking the square root

# R-squared (R^2): (1.0 = perfect fit. 0.0 = as good as simply guessing)
# The proportion of variance in the target variable explained by your feature set.

# Using MAE alongside R^2 is ideal. 
# MAE indicates the practical magnitude of error in SOC units, 
# R^2 indicates how much explanatory power the model has across different farms

# pip install pandas numpy scikit-learn wandb
# To Run: Open the Terminal and Run the script:
# python train_baseline.py

import os
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
import wandb

def main():
    # 1. Initialize Weights & Biases Run
    wandb.init(
        project="soil-organic-carbon-prediction",
        name="random-forest-leakage-free-baseline",
        config={
            "model_type": "RandomForestRegressor",
            "n_estimators": 100,
            "random_state": 42,
            "cv_strategy": "GroupKFold",
            "n_splits": 5,
            "note": "Removed post-treatment leakage (treatment_b_soc)"
        }
    )
    
    config = wandb.config

    # 2. Load Dataset
    data_path = "./ml_ready_datasets/ml_dataset3.csv"
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Dataset not found at {data_path}. Ensure it is in the working directory.")
    
    df = pd.read_csv(data_path)
    print(f"Loaded dataset with shape: {df.shape}")

    # 3. Define Strictly Leakage-Free Feature Set
    # We drop sitecode, IDs, target, AND post-treatment measurements like treatment_b_soc
    drop_cols = [
        'sitecode', 
        'treatmentid_control', 
        'treatmentid_treatment', 
        'treatment_b_sand',
        'treatment_b_silt',
        'treatment_b_clay',
        'treatment_bd_2mm',
        'target_b_soc_diff', 
        'treatment_b_soc'  # <-- LEAKAGE IF INCLUDED treatment soil sample data or target variable
    ]
    
    X = df.drop(columns=drop_cols)
    y = df['target_b_soc_diff']
    groups = df['sitecode']

    # Separate categorical and numerical columns
    categorical_cols = X.select_dtypes(include=['object', 'category']).columns.tolist()
    numerical_cols = X.select_dtypes(include=['int64', 'float64']).columns.tolist()

    # 4. Set up Preprocessing & Modeling Pipeline
    preprocessor = ColumnTransformer(
        transformers=[
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical_cols)
        ],
        remainder='passthrough'
    )

    model = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('regressor', RandomForestRegressor(
            n_estimators=config.n_estimators,
            random_state=config.random_state
        ))
    ])

    # 5. GroupKFold Cross-Validation Setup
    gkf = GroupKFold(n_splits=config.n_splits)

    maes, rmses, r2s = [], [], []

    print("\n--- Starting Leakage-Free GroupKFold Cross-Validation ---")
    for fold, (train_idx, val_idx) in enumerate(gkf.split(X, y, groups=groups)):
        X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
        y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]

        # Fit model on training folds
        model.fit(X_train, y_train)

        # Predict on validation fold (unseen farm sites)
        preds = model.predict(X_val)

        # Calculate metrics
        fold_mae = mean_absolute_error(y_val, preds)
        fold_rmse = np.sqrt(mean_squared_error(y_val, preds))
        fold_r2 = r2_score(y_val, preds)

        maes.append(fold_mae)
        rmses.append(fold_rmse)
        r2s.append(fold_r2)

        print(f"Fold {fold + 1} | MAE: {fold_mae:.4f} | RMSE: {fold_rmse:.4f} | R^2: {fold_r2:.4f}")

        wandb.log({
            f"fold_{fold + 1}/mae": fold_mae,
            f"fold_{fold + 1}/rmse": fold_rmse,
            f"fold_{fold + 1}/r2": fold_r2
        })

    # 6. Aggregate Summary
    mean_mae, std_mae = np.mean(maes), np.std(maes)
    mean_rmse, std_rmse = np.mean(rmses), np.std(rmses)
    mean_r2, std_r2 = np.mean(r2s), np.std(r2s)

    print("\n--- Cross-Validation Summary (Leakage-Free) ---")
    print(f"Mean MAE:  {mean_mae:.4f} (+/- {std_mae:.4f})")
    print(f"Mean RMSE: {mean_rmse:.4f} (+/- {std_rmse:.4f})")
    print(f"Mean R^2:  {mean_r2:.4f} (+/- {std_r2:.4f})")

    wandb.log({
        "cv/mean_mae": mean_mae,
        "cv/std_mae": std_mae,
        "cv/mean_rmse": mean_rmse,
        "cv/std_rmse": std_rmse,
        "cv/mean_r2": mean_r2,
        "cv/std_r2": std_r2
    })

    # 7. Feature Importances
    model.fit(X, y)
    cat_encoder = model.named_steps['preprocessor'].named_transformers_['cat']
    cat_feature_names = cat_encoder.get_feature_names_out(categorical_cols).tolist()
    all_feature_names = cat_feature_names + numerical_cols
    
    importances = model.named_steps['regressor'].feature_importances_

    feat_imp_df = pd.DataFrame({
        'feature': all_feature_names,
        'importance': importances
    }).sort_values(by='importance', ascending=False)

    wandb_table = wandb.Table(dataframe=feat_imp_df.head(20))
    wandb.log({"top_feature_importances": wandb_table})

    print("\nTop 5 Features in Leakage-Free Model:")
    print(feat_imp_df.head(5))

    wandb.finish()
    print("\nTraining complete and logged to Weights & Biases!")

if __name__ == "__main__":
    main()