from audios import guiones


def _guion_alarmas(*alarmas: tuple[str, str]) -> str:
    consulta = {
        "explicacion": ["Hola."],
        "medicamentos": [
            {"nombre": "A", "paraQue": "B", "cuanto": "C", "hora": "D", "frecuencia": "E"}
        ],
        "cuidados": [],
        "examenes": [],
        "cita": None,
        "preguntas": ["¿Algo?"],
        "alarmas": [{"titulo": titulo, "detalle": detalle} for titulo, detalle in alarmas],
    }
    return guiones(consulta)["alarmas"]


def test_cada_senal_termina_en_un_solo_punto():
    guion = _guion_alarmas(("Labios morados.", "O las uñas"), ("Confusión", "Muy dormida.."))
    assert guion.endswith(
        "Primera señal: labios morados, o las uñas. Segunda señal: confusión, muy dormida."
    )


def test_con_mas_senales_que_ordinales_sigue_numerando():
    guion = _guion_alarmas(*[("Fiebre", "Alta.")] * 12)
    assert "Décima señal: fiebre, alta. Señal 11: fiebre, alta. Señal 12: fiebre, alta." in guion
