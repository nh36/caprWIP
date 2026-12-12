import os
from os.path import isfile, join
from flask import Flask, Response, jsonify, request, abort
from flask_cors import CORS
from functools import wraps
from compile_lexicon_to_json import compile_to_json, compile_to_json_full_cognates
from refish import refish
from compare_fst import compare_fst
import glob
from germanic_models import ModelUnavailable, UnknownModel, model_bin_path, model_name, tool_path

app = Flask(__name__)
CORS(app)


@app.errorhandler(UnknownModel)
def unknown_model(error):
    return jsonify({"message": str(error)}), 400


@app.errorhandler(ModelUnavailable)
def unavailable_model(error):
    return jsonify({"message": str(error)}), 503


def _resp(success: bool, message: str, data: object = None):
    """
    Return a JSON API response
    :param success: did the request succeed?
    :param message: what happened?
    :param data: any application specific data
    """

    return Response({
        "meta": {
            "success": success,
            "message": message
        },
        "data": data
    }, mimetype="application/json")

def with_json(*outer_args):
    """
    Get JSON API request body
    :param outer_args: *args (str) of JSON keys
    """

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            _json_body = {}
            for arg in outer_args:
                if not request.json:
                    return _resp(False, "JSON body must not be empty")
                val = request.json.get(arg)
                if val != None and val != "":
                    _json_body[arg] = val
                else:
                    return _resp(False, "Required argument " + arg + " is not defined.")
            return func(*args, **kwargs, json_body=_json_body)

        return wrapper

    return decorator

# /list-inputs returns all input file names
@app.route("/list-inputs")
def list_inputs():
    files = [f.split("/")[-1] for f in glob.glob("/usr/app/data/*.tsv")]
    # Only expose the production datasets we support in the UI dropdown.
    allowed_inputs = {
        "germanic-aligned-final.tsv",
        "burmish-aligned-final.tsv",
        "celtic-aligned-final.tsv",
    }
    filtered = sorted([f for f in files if f in allowed_inputs])
    return {"inputs": filtered}

# /get-transducers will return the text of a transducer file if it exists with
# the given name in /fsts
@app.route("/get-transducers", methods=["POST"])
@with_json("name")
def get_transducer(json_body):
    if json_body["name"] == "germanic.txt":
        model = model_name(request.json.get("model"))
        tool_path()
        from sc047_models import editor_source
        nonfinal = request.json.get("nonfinal")
        if nonfinal is None:
            try:
                model_bin_path(model, nonfinal=True)
                nonfinal = True
            except ModelUnavailable:
                pass
        if nonfinal is True:
            from oe_nonfinal_application import contextual_editor_source
            editor_source = contextual_editor_source
        return {"name": json_body["name"], "model": model,
                "transducer": editor_source(model)}
    files = [f.split("/")[-1] for f in glob.glob("/usr/app/fsts/*.txt")]
    
    new_transducer = ""
    if json_body["name"] in files:
        new_transducer = ""
        with open(os.path.join("/usr/app/fsts/", json_body["name"]), encoding="utf-8") as fst_file:
            new_transducer = fst_file.read()
    return {
        "name": json_body["name"],
        "transducer": new_transducer
        }

# /new-board gives us the compiled format of our source material after it has been run through Lexstat
@app.route("/new-board", methods=["POST"])
@with_json("dataPath", "transducer")
def new_board(json_body):
    if json_body["dataPath"]:
        transducer = json_body["transducer"]
        if not transducer or (isinstance(transducer, str) and transducer.strip() == ""):
            transducer = "internal"
        return compile_to_json_full_cognates(
            json_body["dataPath"], transducer, model=request.json.get("model"))

    return compile_to_json_full_cognates("./pipeline/output/germanic/stage3/germanic-aligned-final.tsv")

# /refish-board returns the output of the refishing algorithm for cognate reassignment 
@app.route("/refish-board", methods=["POST"])
@with_json("columns", "boards", "syllables", "fstDoculects", "transducer")
def refish_board(json_body):
    if (json_body['transducer'] == 'internal'):
        del json_body['transducer']
    if request.json.get("model") is not None or "Old_English" in json_body["fstDoculects"]:
        json_body["model"] = model_name(request.json.get("model"))

    try:
        board = refish(json_body)
    except ModelUnavailable:
        raise
    except RuntimeError as err:
        resp = jsonify({"message": str(err)})
        resp.status_code = 500
        return resp
    return board


# /compare-fst returns the correspondence patterns for the transducer interface
@app.route("/compare-fst", methods=["POST"])
@with_json("langsUnderStudy", "oldTransducer", "newTransducer", "board")
def compare(json_body):
    for side in ("old", "new"):
        field = f"{side}Model"
        if request.json.get(field) is not None:
            json_body[field] = model_name(request.json[field])
    return compare_fst(json_body)
