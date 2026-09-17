from flask import Flask
import pymongo


app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "./static/imagenes"


miConexion = pymongo.MongoClient("mongodb://localhost:27017")


baseDatos = miConexion["GESTIONPRODUCTOS"]


productos = baseDatos["PRODUCTOS"]

from controladores.controllerProducto import *

if __name__ == "__main__":
    app.run(port=3000, debug=True)