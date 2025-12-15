# %%
"""Plotting referendum results in pandas.

In short, we want to make beautiful map to report results of a referendum. In
some way, we would like to depict results with something similar to the maps
that you can find here:
https://github.com/x-datascience-datacamp/datacamp-assignment-pandas/blob/main/example_map.png

To do that, you will load the data as pandas.DataFrame, merge the info and
aggregate them by regions and finally plot them on a map using `geopandas`.
"""

import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt


def load_data():
    """Load data from the CSV files referundum/regions/departments."""
    referendum = pd.read_csv("data/referendum.csv", sep=";")
    regions = pd.read_csv("data/regions.csv")
    departments = pd.read_csv("data/departments.csv")

    return referendum, regions, departments


def merge_regions_and_departments(regions, departments):
    """Merge regions and departments in one DataFrame.

    The columns in the final DataFrame should be:
    ['code_reg', 'name_reg', 'code_dep', 'name_dep']
    """
    merged = pd.merge(
        regions,
        departments,
        left_on="code",
        right_on="region_code",
        suffixes=("_x", "_y"),
        how="inner",
    )
    print(merged.shape)
    return pd.DataFrame(
        {
            "code_reg": merged["region_code"],
            "name_reg": merged["name_x"],
            "code_dep": merged["code_y"],
            "name_dep": merged["name_y"],
        }
    )


def merge_referendum_and_areas(referendum, regions_and_departments):
    """Merge referendum and regions_and_departments in one DataFrame.

    You can drop the lines relative to DOM-TOM-COM departments, and the
    french living abroad, which all have a code that contains `Z`.

    DOM-TOM-COM departments are departements that are remote from metropolitan
    France, like Guadaloupe, Reunion, or Tahiti.
    """

    # Drom Dom Tom and COM
    regions_and_departments["code_dep"] = (
        regions_and_departments["code_dep"]
        .astype(str)
        .str.strip()
        .str.lstrip("0")
    )
    filtered = regions_and_departments[
        ~regions_and_departments["code_dep"].str.contains("Z")
    ]
    # print(filtered.dropna().shape)
    # print the departments
    filtered["code_dep"] = filtered["code_dep"]
    merged = pd.merge(
        filtered,
        referendum,
        left_on="code_dep",
        right_on="Department code",
        # how="right",
    )
    # merged.fillna("", inplace=True)
    merged = merged.dropna()

    return merged


def compute_referendum_result_by_regions(referendum_and_areas):
    """Return a table with the absolute count for each region.

    The return DataFrame should be indexed by `code_reg` and have columns:
    ['name_reg', 'Registered', 'Abstentions', 'Null', 'Choice A', 'Choice B']
    """
    return pd.DataFrame(
        {
            "name_reg": referendum_and_areas.groupby("code_reg")[
                "name_reg"
            ].first(),
            "Registered": referendum_and_areas.groupby("code_reg")[
                "Registered"
            ].sum(),
            "Abstentions": referendum_and_areas.groupby("code_reg")[
                "Abstentions"
            ].sum(),
            "Null": referendum_and_areas.groupby("code_reg")["Null"].sum(),
            "Choice A": referendum_and_areas.groupby("code_reg")[
                "Choice A"
            ].sum(),
            "Choice B": referendum_and_areas.groupby("code_reg")[
                "Choice B"
            ].sum(),
        }
    )


def plot_referendum_map(referendum_result_by_regions):
    """Plot a map with the results from the referendum.

    * Load the geographic data with geopandas from `regions.geojson`.
    * Merge these info into `referendum_result_by_regions`.
    * Use the method `GeoDataFrame.plot` to display the result map. The results
      should display the rate of 'Choice A' over all expressed ballots.
    * Return a gpd.GeoDataFrame with a column 'ratio' containing the results.
    """

    geo_data = gpd.read_file("data/regions.geojson")
    merged_data = pd.merge(
        geo_data,
        referendum_result_by_regions,
        left_on="code",
        right_index=True,
    )
    merged_data["ratio"] = merged_data["Choice A"] / (
        merged_data["Choice A"] + merged_data["Choice B"]
    )
    gpd.GeoDataFrame(merged_data).plot(
        column="ratio", legend=True, cmap="OrRd"
    )
    return gpd.GeoDataFrame(merged_data)


if __name__ == "__main__":

    referendum, df_reg, df_dep = load_data()
    regions_and_departments = merge_regions_and_departments(df_reg, df_dep)
    referendum_and_areas = merge_referendum_and_areas(
        referendum, regions_and_departments
    )
    referendum_results = compute_referendum_result_by_regions(
        referendum_and_areas
    )
    print(referendum_results)

    plot_referendum_map(referendum_results)
    plt.show()

# %%
