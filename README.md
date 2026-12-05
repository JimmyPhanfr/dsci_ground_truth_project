# dsci\_ground\_truth\_project

Machine Learning Project for DSCI 4350 Fall 2026
Project Members: Jimmy Phan, Andi Covel, Ethan Mote

Problem statement: Can machine learning models trained on long term soil treatment data predict 
the change in soil organic carbon (SOC) on new sites, using only information known beforehand? 

The project has developed multiple models, but the final model after evalutaion is a Tuned Random Forest. 
See
ground_truth_modeling.ipynb
for model development and evaluation

and
ground_truth_soc_packaged\src\ground_truth_soc\model.py
for more details on the final model implementation.

# Visit the Streamlit Deployment at https://groundtruth-project.streamlit.app/
As dashboard was developed for users to test the model on their own fields, and when running, can be visited.
However, to run the dashboard locally, view the instructions below to download dependencies.

To install required depencies before running the code, please refer below. 

# Project Environment Setup
# Follow these steps to create an isolated virtual environment and install all required Python dependencies.

0. Create a Virtual Environment (SHOULD BE DONE ALREADY! DO NOT DO unless .venv is not the project folder)

    Open your terminal in the project root directory and run:

    macOS / Linux:
    $ python3 -m venv venv

    Windows:
    $ python -m venv venv

1. Activate the Virtual Environment (Should automatically be activated on project open, if it is skip this step.)

    macOS / Linux:
    $ source .venv/bin/activate

    Windows (Command Prompt):
    $ .venv\Scripts\activate

    Windows (PowerShell):
    $ .\.venv\Scripts\Activate.ps1

    (You should see (venv) appear at the beginning of your terminal prompt once activated.)

2. Install Dependencies

    With the virtual environment active, install the required packages:

    $ pip install --upgrade pip (You may need to update pip, if so, run the exact command that pip suggested in the terminal to update)
    $ pip install -r requirements-dev.txt

    PLEASE NOTE THAT "requirements.txt" is used for streamlit deployment, while "requirements-dev.txt" is used for development.

3. Register Kernel for Jupyter Notebook (Optional)

    If you are running the .ipynb notebook in VS Code or Jupyter, register your virtual environment so you can select it as your notebook kernel:

    $ python -m ipykernel install --user --name=soc-modeling-env --display-name "Python (SOC Modeling)"

4. Select the .venv as the python environment - the code should be ready to execute.

# Run the Dashboard (locally)
# Follow these steps to run the dashboard locally

1. Install Dependencies

    This should already be fulfilled, else, follow step 1 and 2 for setting up the project envirnment
    The dashboard requires several python libraries to run

2. Execute script in the terminal, run the following exactly:

    $ streamlit run dashboard\app.py        

3. Exit the dashboard

    While in the terminal, execute the command: ctrl + c
    This should abort the streamlit dashboard app and grant normal access to the terminal again.
