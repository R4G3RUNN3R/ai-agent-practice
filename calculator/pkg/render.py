import json

def format_json_output(expression, result, indent=2):
    value = int(result) if isinstance(result,float) and result.is_integer() else result
    return json.dumps(dict(expression=expression, result=value),indent=indent)
