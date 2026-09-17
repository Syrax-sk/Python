from app import app, productos
from flask import request, render_template, redirect
import pymongo
from werkzeug.utils import secure_filename
import os
from bson.objectid import ObjectId


def consultarProductoPorCodigo(codigo):
    try:
        consulta = {"codigo": codigo}
        producto = productos.find_one(consulta)
        if producto is not None:
            return True
        else:
            return False
    except pymongo.errors as error:
        print(error)
        return False


@app.route("/")
def inicio():
    try:
        listaProductos = productos.find()
        return render_template("listarProductos.html", listaProductos=listaProductos)
    except pymongo.errors as error:
        return render_template("listarProductos.html", mensaje=str(error), listaProductos=[])


@app.route("/agregarProducto", methods=["POST"])
def agregarProducto():
    try:
        mensaje = ""
        
        codigo = int(request.form["txtCodigo"])
        nombre = request.form["txtNombre"]
        precio = int(request.form["txtPrecio"])
        categoria = request.form["cbCategoria"]
        
        
        archivo = request.files["fileFoto"]
        nombreArchivo = secure_filename(archivo.filename)
        listaNombreArchivo = nombreArchivo.rsplit(".", 1)
        extension = listaNombreArchivo[1].lower()
        
        
        producto = {
            "codigo": codigo,
            "nombre": nombre,
            "precio": precio,
            "categoria": categoria
        }
        
        
        existe = consultarProductoPorCodigo(codigo)
        
        if existe:
            mensaje = "Ya existe producto con ese código"
            return render_template("frmAgregarProducto.html", producto=producto, mensaje=mensaje)
        else:
            
            resultado = productos.insert_one(producto)
            if resultado.acknowledged:
                mensaje = "Producto Agregado Correctamente"
                
                idProducto = resultado.inserted_id
                nuevoNombre = str(idProducto) + "." + str(extension)
                archivo.save(os.path.join(app.config["UPLOAD_FOLDER"], nuevoNombre))
                return redirect("/")
            
    except Exception as error:
        mensaje = str(error)
        producto = {
            "codigo": request.form.get("txtCodigo"),
            "nombre": request.form.get("txtNombre"),
            "precio": request.form.get("txtPrecio"),
            "categoria": request.form.get("cbCategoria")
        }
        return render_template("frmAgregarProducto.html", producto=producto, mensaje=mensaje)


@app.route("/consultar/<string:idProducto>", methods=["GET"])
def consultarPorId(idProducto):
    try:
        idObj = ObjectId(idProducto)
        consulta = {"_id": idObj}
        producto = productos.find_one(consulta)
        return render_template("frmEditarProducto.html", producto=producto)
    except pymongo.errors as error:
        mensaje = str(error)
        listaProductos = productos.find()
        return render_template("listarProductos.html", mensaje=mensaje, listaProductos=listaProductos)


@app.route("/actualizar", methods=["POST"])
def actualizarProducto():
    try:
        codigo = int(request.form["txtCodigo"])
        nombre = request.form["txtNombre"]
        precio = int(request.form["txtPrecio"])
        categoria = request.form["cbCategoria"]
        idProducto = ObjectId(request.form["idProducto"])
        
        criterio = {"_id": idProducto}
        datosActualizar = {
            "codigo": codigo,
            "nombre": nombre,
            "precio": precio,
            "categoria": categoria
        }
        
        consulta = {"$set": datosActualizar}
        resultado = productos.update_one(criterio, consulta)
        
        if resultado.acknowledged:
            mensaje = "Producto Actualizado"
            
            archivo = request.files.get("fileFoto")
            if archivo and archivo.filename != "":
                nombreArchivo = secure_filename(archivo.filename)
                listaNombreArchivo = nombreArchivo.rsplit(".", 1)
                extension = listaNombreArchivo[1].lower()
                nombreArchivoActualizar = str(idProducto) + "." + str(extension)
                archivo.save(os.path.join(app.config["UPLOAD_FOLDER"], nombreArchivoActualizar))
                
        return redirect("/")
    except pymongo.errors as error:
        mensaje = str(error)
        listaProductos = productos.find()
        return render_template("listarProductos.html", mensaje=mensaje, listaProductos=listaProductos)


@app.route("/eliminar/<string:idProducto>", methods=["GET"])
def eliminarProducto(idProducto):
    try:
        idObj = ObjectId(idProducto)
        consulta = {"_id": idObj}
        resultado = productos.delete_one(consulta)
        if resultado.acknowledged:
            mensaje = "Producto eliminado"
        else:
            mensaje = "Problemas al Eliminar"
    except pymongo.errors as error:
        mensaje = str(error)
        
    listaProductos = productos.find()
    return render_template("listarProductos.html", mensaje=mensaje, listaProductos=listaProductos)

@app.route("/agregarProducto", methods=["GET"])
def formAgregarProducto():
    return render_template("frmAgregarProducto.html")