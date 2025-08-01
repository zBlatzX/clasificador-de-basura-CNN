# main.py
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import tensorflow as tf
import numpy as np
from PIL import Image
import io

app = FastAPI()

# Permitir CORS (ajusta allow_origins en producción)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Carga el modelo .h5 (asegúrate de que esté en la misma carpeta)
model = tf.keras.models.load_model("modelo.h5")

# Etiquetas de las clases del dataset extendido
class_names = [
    "battery", "biological", "brown-glass", "cardboard", "clothes",
    "green-glass", "metal", "paper", "plastic", "shoes", "trash", "white-glass"
]

# Función para preprocesar la imagen según tu modelo
def preprocess_image(image_bytes):
    image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
    image = image.resize((64, 64))  # Cambia el tamaño si tu modelo espera otro
    image_array = np.array(image) / 255.0  # Normaliza (0-1)
    input_array = np.expand_dims(image_array, axis=0)  # Añade batch dimension
    return input_array

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    # Leer archivo de imagen subido
    image_bytes = await file.read()
    
    # Preprocesar
    input_array = preprocess_image(image_bytes)
    
    # Predecir con el modelo
    prediction = model.predict(input_array)[0]  # Resultado para 1 imagen
    
    # Obtener índice y confianza
    predicted_index = int(np.argmax(prediction))
    confidence = float(np.max(prediction))
    
    # Devolver JSON con clase y confianza
    return {
        "class": class_names[predicted_index],
        "confidence": round(confidence, 4),
        "raw": prediction.tolist()
    }
