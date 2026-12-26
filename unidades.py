"""Conversión kg <-> lb. Todo se guarda en kg; lb solo al ingresar o mostrar."""

KG_POR_LB = 0.45359237  # valor exacto, por definición internacional


def lb_a_kg(lb: float) -> float:
    return lb * KG_POR_LB


def kg_a_lb(kg: float) -> float:
    return kg / KG_POR_LB
