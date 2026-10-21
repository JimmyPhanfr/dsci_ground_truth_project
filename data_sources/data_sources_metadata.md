###### This file is intended to identify the use of all the data sources used in this project as well as where to download them. There should be other readme files for each dataset, with comments and plans of what to do. Please write and document.



#### 1\) Carob Soil Samples

**Download Link:** https://www.soilhive.ag/datasets/38?source=app



**Key information:** CAROB is a community project that uses a collaborative and open-source approach to standardize and compile open agricultural research data from experiments and surveys. The goal is to facilitate the further use of these data in research and development. The project compiled agricultural research data into groups with similar variables. This resource ("soil\_samples") combines 10 standardized individual data sources, aggregating several soil biological, chemical, and physical parameters from 76 countries into a comprehensive dataset.



**Planned usage:** Primary Tabular Targets - Ground-truth SOC/SOM labels, soil depth, bulk density, and field-level management data.





#### 2\) NAPESHM (North American Project to Evaluate Soil Health Measurements) Dataset

**Download Link:** https://agdatacommons.nal.usda.gov/articles/dataset/North\_American\_Project\_to\_Evaluate\_Soil\_Health\_Measurements\_Dataset/25632270?file=46794877



**Key information:** The data available are a compilation of data collected and curated by Soil Health Institute from 94 long-term agricultural research sites across the United States and Mexico. Metadata includes location (lat/long) for each site, name, year it became a research site, 10-year summary weather variables based on the Daymet daily surface weather data set, year each treatment began, the categorical management attributes and detailed management data, and other metadata. 508 treatments are represented. Data is provided for 1453 experimental units (plots) that were sampled. 110 analyses (data columns) are reported for each experimental unit. Five more data columns are provided on nutrient analytes (ammonium acetate extraction, DTPA extraction, Olsen P) that were performed conditional on pH. Phospholipid Fatty Acid (PLFA) reports are provided on 109 biomarkers.



**Planned usage:** Primary Tabular Targets - Ground-truth SOC/SOM labels, soil depth, bulk density, and field-level management data.



#### 3\) SoDaH (SOils DAta Harmonization) Database

**Download Link:** https://essd.copernicus.org/articles/13/1843/2021/essd-13-1843-2021-assets.html



**Key information:** A flexible database designed to harmonize diverse SOM datasets from multiple research networks.



**Planned usage:** Primary Tabular Targets - Ground-truth SOC/SOM labels, soil depth, bulk density, and field-level management data.



#### 4\) RaCa (Rapid Carbon Assessment) Datasets

**Download Link:** https://www.nrcs.usda.gov/resources/data-and-reports/rapid-carbon-assessment-raca



**Key information:** 144,833 samples were collected from the upper 1 meter of 32,084 soil profiles at 6,017 randomly selected locations for measurement of organic and inorganic carbon by visible and near infrared (VNIR) spectroscopy and bulk density by traditional methods. NRI sites were used as the basis for random selection of sample sites stratified by soil group within RaCA Region and land use/land cover (LULC) within soil group. Soil morphology and landscape characteristics were described at each site and limited vegetation and agricultural management information was collected from each location. Sample collection and analysis involved more than 300 soil scientists and assistance from 24 universities.



**Planned usage:** Primary Tabular Targets - Ground-truth SOC/SOM labels, soil depth, bulk density, and field-level management data.



#### 5\) USGS Data Raster GeoTiffs

**Download Link:** https://www.sciencebase.gov/catalog/item/5fd7c19cd34e30b9123cb51f



**Key information:** The dataset consists of three raster GeoTIFF files describing the following soil properties in the US: available water capacity, field capacity, and soil porosity. The input data were obtained from the gridded National Soil Survey Geographic (gNATSGO) Database and the Gridded Soil Survey Geographic (gSSURGO) Database with Soil Data Development tools provided by the Natural Resources Conservation Service. The soil characteristics derived from the databases were Available Water Capacity (AWC), Water Content (one-third bar) (WC), and Bulk Density (one-third bar) (BD) aggregated as weighted average values in the upper 1 m of soil. AWC and WC layers were converted to mm/m to express respectively available water capacity and field capacity in 1 m of soil, and BD layer was used to produce soil porosity raster assuming that the average particle density of soils is equal to 2.65 g/cm3. For each soil property, soil maps with CONUS, Alaska, and Hawaii geographic coverages were derived from separate databases and combined into one file. To replace no data values within a raster, we used data values statistically derived from neighboring cell values. The final product is provided in a GeoTIFF format and therefore can be easily integrated into raster-based models requiring estimates of soil characteristics in the US.



**Planned usage:** Secondary - Physical Environment Rasters - Point-extracted soil physical properties (AWC, Porosity, Field Capacity).



#### 6\) USDA NASS Crop Sequence Boundaries (CSB)

**Download Link:** https://www.nass.usda.gov/Research\_and\_Science/Crop-Sequence-Boundaries/index.php



**Key information:** CSB produces estimates of field boundaries, crop acreage, and crop rotations across the contiguous United States. It uses satellite imagery with other public data and is open source allowing users to conduct area and statistical analysis of planted U.S. commodities and provides insight on farmer cropping decisions.

NASS needed a representative field to predict crop planting based on common crop rotations such as corn-soy and ERS is using this product to study changes in farm management practices like tillage or cover cropping over time.

CSB represents non-confidential single crop field boundaries over a set time frame. It does not contain personal identifying information. The boundaries captured are of crops grown only, not ownership boundaries or tax parcels (unit of property). The data are from satellite imagery and publicly available data, it does not come from producers or agencies like the Farm Service Agency.



**Planned usage:** Ancillary (as needed) - Conditional Feature Extraction - Use only to attempt to fill missing multi-year crop sequences for points in RaCA or CAROB that lack detailed rotation logs.

