import pytest

from app.config import Settings
from app.pipeline import BirdCBIRPipeline


def test_seven_descriptors_have_no_reserved_dimensions():
    settings=Settings(_env_file=None)
    assert settings.active_dimensions==3537
    from app.features.extractor import COLOR_DIM, TEXTURE_DIM, SHAPE_DIM
    assert (COLOR_DIM,TEXTURE_DIM,SHAPE_DIM)==(504,46,2987)
    assert COLOR_DIM+TEXTURE_DIM+SHAPE_DIM==settings.active_dimensions
    assert not hasattr(settings,'texture_lbp_weight')
    assert not hasattr(BirdCBIRPipeline(settings).extractor,'include_lbp')


def test_invalid_group_weights_are_rejected():
    with pytest.raises(ValueError):
        Settings(_env_file=None,weight_color=.9)
