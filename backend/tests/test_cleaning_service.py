import pandas as pd
import pytest

from backend.app.services.cleaning_service import clean_dataframe


@pytest.fixture
def sample_dataframe():

    return pd.DataFrame({
        "product": [
            "Laptop",
            "Mouse",
            "Mouse",
            "Keyboard",
            "Monitor"
        ],
        "quantity": [
            2,
            5,
            5,
            3,
            None
        ],
        "price": [
            4500,
            80,
            80,
            150,
            1200
        ]
    })


def test_remove_duplicates(sample_dataframe):

    cleaned, result = clean_dataframe(
        sample_dataframe,
        remove_duplicates=True
    )

    assert len(cleaned) == 4
    assert result["summary"]["duplicates_removed"] == 1
    assert result["summary"]["duplicates_after"] == 0


def test_drop_missing_values(sample_dataframe):

    cleaned, result = clean_dataframe(
        sample_dataframe,
        missing_values="drop_rows"
    )

    assert len(cleaned) == 4
    assert result["summary"]["missing_rows_removed"] == 1
    assert result["summary"]["missing_values_after"] == 0


def test_fill_missing_values(sample_dataframe):

    cleaned, result = clean_dataframe(
        sample_dataframe,
        missing_values="fill_value",
        fill_value=0
    )

    assert cleaned["quantity"].isna().sum() == 0
    assert cleaned.loc[4, "quantity"] == 0
    assert result["summary"]["missing_values_after"] == 0


def test_keep_missing_values(sample_dataframe):

    cleaned, result = clean_dataframe(
        sample_dataframe,
        missing_values="keep"
    )

    assert cleaned["quantity"].isna().sum() == 1
    assert result["summary"]["missing_values_after"] == 1


def test_convert_column_types(sample_dataframe):

    cleaned, result = clean_dataframe(
        sample_dataframe,
        column_types={
            "quantity": "integer",
            "product": "string"
        }
    )

    assert str(cleaned["quantity"].dtype) == "Int64"
    assert str(cleaned["product"].dtype) == "string"

    assert "quantity" in result["operations"]["column_types"]
    assert "product" in result["operations"]["column_types"]


def test_invalid_column(sample_dataframe):

    with pytest.raises(ValueError):

        clean_dataframe(
            sample_dataframe,
            column_types={
                "unknown_column": "integer"
            }
        )


def test_invalid_conversion(sample_dataframe):

    with pytest.raises(ValueError):

        clean_dataframe(
            sample_dataframe,
            column_types={
                "product": "integer"
            }
        )


def test_original_dataframe_is_not_modified(sample_dataframe):

    original = sample_dataframe.copy(deep=True)

    clean_dataframe(
        sample_dataframe,
        remove_duplicates=True,
        missing_values="drop_rows"
    )

    pd.testing.assert_frame_equal(
        sample_dataframe,
        original
    )