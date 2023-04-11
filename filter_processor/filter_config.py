import json


class FilterConfig:
    def __init__(self,
                 autotone: bool,
                 autocontrast: bool,
                 sharpen: bool,
                 vintage: bool):
        self.autotone = autotone
        self.autocontrast = autocontrast
        self.sharpen = sharpen
        self.vintage = vintage


def filter_config_decoder(d):
    return FilterConfig(d['autotone'],
                        d['autocontrast'],
                        d['sharpen'],
                        d['vintage'])


def from_json(json_str: str) -> FilterConfig:
    return json.loads(json_str, object_hook=filter_config_decoder)
