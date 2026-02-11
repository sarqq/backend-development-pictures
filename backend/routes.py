from . import app
import os
import json
from flask import jsonify, request, make_response, abort, url_for  # noqa; F401

SITE_ROOT = os.path.realpath(os.path.dirname(__file__))
json_url = os.path.join(SITE_ROOT, "data", "pictures.json")
data: list = json.load(open(json_url))

######################################################################
# RETURN HEALTH OF THE APP
######################################################################
@app.route("/health")
def health():
    return jsonify(dict(status="OK")), 200


######################################################################
# COUNT THE NUMBER OF PICTURES
######################################################################
@app.route("/count")
def count():
    """return length of data"""
    if data:
        return jsonify(length=len(data)), 200

    return {"message": "Internal server error"}, 500


######################################################################
# GET ALL PICTURES
######################################################################
@app.route("/picture", methods=["GET"])
def get_pictures():
    if data:
        return jsonify(data), 200
    
    return {"message": "Internal server error"}, 500


######################################################################
# GET PICTURE BY ID
######################################################################
@app.route("/picture/<int:id>", methods=["GET"])
def get_picture_by_id(id):
    if not data:
        return {"Message": "Internal server error"}, 500
    
    for picture in data:
        if picture["id"] == id:
            return jsonify(picture), 200
    
    return {"Message": f"No picture found with id '{id}'."}, 404


######################################################################
# CREATE A PICTURE
######################################################################
@app.route("/picture", methods=["POST"])
def create_picture():
    new_picture = request.json

    # invalid input -> 422
    if not new_picture:
        return {"Message": "Invalid input parameter."}, 422

    try:
        for picture in data:
            # duplicate id -> 302
            if picture['id'] == new_picture['id']:
                return {"Message": f"picture with id {new_picture['id']} already present"}, 302
    except (NameError, KeyError):
        return {"Message": "Internal server error."}, 500
        
    # add new picture -> 201
    data.append(new_picture)
    return new_picture, 201
    


######################################################################
# UPDATE A PICTURE
######################################################################
@app.route("/picture/<int:id>", methods=["PUT"])
def update_picture(id):
    update = request.json

    # invalid input -> 422
    if not update:
        return {"Message": "Invalid input parameter."}, 422

    try:
        # find picture to be updated
        for picture in data:
            if picture['id'] == update['id']:
                data.remove(picture)
                data.append(update)
                return update, 200

        # no picture found -> 404
        return {"Message": "picture not found"}, 404
    except (NameError, KeyError):
        return {"Message": "Internal server error."}, 500


######################################################################
# DELETE A PICTURE
######################################################################
@app.route("/picture/<int:id>", methods=["DELETE"])
def delete_picture(id):
    if not data:
        return {"Message": "Internal server error."}, 500
    
    # find picture to be deleted
    for picture in data:
        if picture['id'] == id:
            data.remove(picture)
            return {}, 204

    # no picture found -> 404
    return {"Message": "picture not found"}, 404
