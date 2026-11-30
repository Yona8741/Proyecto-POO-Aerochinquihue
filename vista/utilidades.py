import unicodedata

def normalizar_texto(texto: str) -> str:
    texto = texto.casefold()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(caracter for caracter in texto if not unicodedata.combining(caracter))
    return " ".join(texto.split())