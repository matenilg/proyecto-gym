"""Conversión kg <-> lb. Todo se guarda en kg; lb solo al ingresar o mostrar."""

KG_POR_LB = 0.45359237  # valor exacto, por definición internacional


def lb_a_kg(lb: float) -> float:
    return lb * KG_POR_LB


def kg_a_lb(kg: float) -> float:
    return kg / KG_POR_LB


def desde_kg(kg: float, unidad: str) -> float:
    """Peso guardado (kg) -> número para mostrar en la unidad pedida, redondeado."""
    if unidad == "lb":
        return round(kg_a_lb(kg), 1)
    return round(kg, 2)


def a_kg(valor: float, unidad: str) -> float:
    """Número ingresado en la unidad pedida -> kg para guardar."""
    return lb_a_kg(valor) if unidad == "lb" else valor


def formatear_peso(kg: float, unidad: str) -> str:
    """60.0, 'kg' -> '60 kg'; 6.8039, 'lb' -> '15 lb'; 62.5, 'kg' -> '62,5 kg'."""
    return f"{desde_kg(kg, unidad):g}".replace(".", ",") + f" {unidad}"
