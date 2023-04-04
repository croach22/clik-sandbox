import logging
from typing import List

from filter_processor.filter_config import FilterConfig
from filter_processor.filters.autocontrast import Autocontrast
from filter_processor.filters.autotone import Autotone
from filter_processor.filter import Filter
from PIL import Image

from filter_processor.filters.sharpen import Sharpen

logger = logging.getLogger()
logger.setLevel(logging.INFO)

class Processor:
    def __init__(self, cfg: FilterConfig):
        self.filter_proccess_chain: List[Filter] = []

        self.build_filter_process_chain(cfg)

    def build_filter_process_chain(self, cfg: FilterConfig):
        if cfg.autotone:
            self.filter_proccess_chain.append(Autotone())
        if cfg.autocontrast:
            self.filter_proccess_chain.append(Autocontrast())
        if cfg.sharpen:
            self.filter_proccess_chain.append(Sharpen())

    def process(self, image: Image):
        ret = image
        for f in self.filter_proccess_chain:
            ret = f.apply(ret)

        return ret
