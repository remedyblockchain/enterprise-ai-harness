from packages.common.schemas import Asset, AssetType, UseCase


def test_asset_schema():
    asset = Asset(asset_id="a1", name="Agent", asset_type=AssetType.agent, owner="team")
    assert asset.asset_type == AssetType.agent


def test_use_case_schema_defaults():
    uc = UseCase(use_case_id="uc1", name="Use Case", owner="owner")
    assert uc.exposure == "internal"
