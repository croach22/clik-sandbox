import logging
from typing import List

from filter_processor.filter_config import FilterConfig
from filter_processor.filters.autocontrast import Autocontrast
from filter_processor.filters.autotone import Autotone
from filter_processor.filter import Filter
from PIL import Image

from filter_processor.filters.point_curve import PointCurve
from filter_processor.filters.sharpen import Sharpen
from filter_processor.filters.temperature import Temperature
from filter_processor.filters.tint import Tint
from filter_processor.filters.vintage import Vintage

logger = logging.getLogger()
logger.setLevel(logging.INFO)

class Processor:
    def __init__(self, cfg: FilterConfig):
        self.filter_process_chain: List[Filter] = []

        self.build_filter_process_chain(cfg)

    def build_filter_process_chain(self, cfg: FilterConfig):
        if cfg.autotone:
            self.filter_process_chain.append(Autotone())
        if cfg.autocontrast:
            self.filter_process_chain.append(Autocontrast())
        if cfg.sharpen:
            self.filter_process_chain.append(Sharpen())
        if cfg.vintage:
            self.filter_process_chain.append(Vintage())
        if cfg.temperature:
            self.filter_process_chain.append(Temperature(cfg.temperature))
        if cfg.tint:
            self.filter_process_chain.append(Tint(cfg.tint))
        if cfg.point_curve:
            self.filter_process_chain.append(PointCurve(cfg.point_curve))

    def process(self, image: Image):
        ret = image
        for f in self.filter_process_chain:
            ret = f.apply(ret)

        return ret
