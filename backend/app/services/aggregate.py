from __future__ import annotations
from typing import Dict, Tuple
import math

def clamp01(x: float) -> float:
    return max(0.0, min(1.0, float(x)))

def merge_sources(
    # Словарь с результатами последнего пройденного пользователем теста
    last_test: Dict[str, float] | None,
    # Словарь с результатами семантического анализа загруженных текстов
    last_text: Dict[str, float] | None,
    # Общее количество текстов, которые пользователь загрузил за всё время
    text_count: int,
    # Общее количество пройденных пользователем тестов
    test_count: int,
    # Итоговый словарь с концептами и их весами
) -> Dict[str, float]:

    # Расчет базового коэффициента доверия для результатов тестирования
    base_test = 0.70 if test_count > 0 else 0.0
    
    # Использование функции насыщения: доверие к текстовым данным растет нелинейно 
    # по мере увеличения объема накопленных материалов
    text_trust = 0.18 + 0.22 * (1 - math.exp(-max(0, text_count) / 3.0)) 
    base_text = text_trust if text_count > 0 else 0.0

    # Суммируем полученные весовые коэффициенты из обоих источников
    s = base_test + base_text
    # Нормализация (суммарное влияние не должно превышать 0.92)
    if s > 0.92:
        k = 0.92 / s
        base_test *= k
        base_text *= k

    out: Dict[str, float] = {}
    keys = set()
    if last_test: keys |= set(last_test.keys())
    if last_text: keys |= set(last_text.keys())

    # Взвешенное суммирование показателей из разных диагностических источников
    for k in keys:
        t = clamp01(last_test.get(k, 0.0) if last_test else 0.0)
        x = clamp01(last_text.get(k, 0.0) if last_text else 0.0)
        out[k] = clamp01(base_test * t + base_text * x)
    return out
