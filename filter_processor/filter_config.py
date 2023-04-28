import json


class FilterConfig:
    def __init__(self,
                 autotone: bool,
                 autocontrast: bool,
                 sharpen: bool,
                 vintage: bool,
                 temperature: float,
                 tint: float,
                 point_curve: list):
        self.autotone = autotone
        self.autocontrast = autocontrast
        self.sharpen = sharpen
        self.vintage = vintage
        self.temperature = temperature
        self.tint = tint
        self.point_curve = point_curve


def filter_config_decoder(d: dict):
    return FilterConfig(d.get('autotone'),
                        d.get('autocontrast'),
                        d.get('sharpen'),
                        d.get('vintage'),
                        float(d.get('temperature')),
                        float(d.get('tint')),
                        d.get('point_curve'))


def from_json(json_str: str) -> FilterConfig:
    return json.loads(json_str, object_hook=filter_config_decoder)
