import json

class FilterConfig:
    def __init__(self,
                 autotone: bool,
                 autocontrast: bool,
                 sharpen: bool):
        self.autotone = autotone
        self.autocontrast = autocontrast
        self.sharpen = sharpen

def filter_config_decoder(d):
    return FilterConfig(d['autotone'],
                        d['autocontrast'],
                        d['sharpen'])



def from_json(jsonStr: str) -> FilterConfig:
    return json.loads(jsonStr, object_hook=filter_config_decoder)


def from_form_data(d: dict) -> FilterConfig:
    return filter_config_decoder(d)
