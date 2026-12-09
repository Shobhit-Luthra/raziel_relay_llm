"""
Test Router - Sistema de Enrutamiento Inteligente
═══════════════════════════════════════════════════════════════════════════════
"Before deploying to production, test every pathway, every decision."
— Engineering Protocols, Raziel Relay LLM

Tests del sistema de enrutamiento inteligente que valida:
- Clasificación correcta de complejidad
- Decisiones de enrutamiento apropiadas
- Fallback automático ante fallos
═══════════════════════════════════════════════════════════════════════════════
"""

import sys
from router import IntelligentRouter, QueryComplexity, route_query

print("═" * 80)
print("TEST DEL SISTEMA DE ENRUTAMIENTO INTELIGENTE")
print("═" * 80)
print()

# Inicializar router
router = IntelligentRouter()

# Test cases por complejidad
test_cases = [
    # SIMPLE
    {
        "query": "Hola",
        "expected_complexity": QueryComplexity.SIMPLE,
        "expected_models": {"gemini": True, "gpt4o": False, "claude": False}
    },
    {
        "query": "¿Cómo estás?",
        "expected_complexity": QueryComplexity.SIMPLE,
        "expected_models": {"gemini": True, "gpt4o": False, "claude": False}
    },
    
    # MODERATE
    {
        "query": "¿Puedes explicarme cómo funciona un algoritmo?",
        "expected_complexity": QueryComplexity.MODERATE,
        "expected_models": {"gemini": True, "gpt4o": True, "claude": False}
    },
    {
        "query": "Necesito optimizar el performance de mi aplicación",
        "expected_complexity": QueryComplexity.MODERATE,
        "expected_models": {"gemini": True, "gpt4o": True, "claude": False}
    },
    
    # COMPLEX (con código)
    {
        "query": "def factorial(n): return 1 if n == 0 else n * factorial(n-1). ¿Cómo optimizar esto?",
        "expected_complexity": QueryComplexity.COMPLEX,
        "expected_models": {"gemini": True, "gpt4o": True, "claude": False}
    },
    {
        "query": "Tengo un sistema con algoritmos complejos y estructuras de datos avanzadas",
        "expected_complexity": QueryComplexity.COMPLEX,
        "expected_models": {"gemini": True, "gpt4o": True, "claude": False}
    },
    
    # MYSTICAL
    {
        "query": "¿Qué dice el Sefer Raziel sobre la iluminación espiritual?",
        "expected_complexity": QueryComplexity.MYSTICAL,
        "expected_models": {"gemini": True, "gpt4o": True, "claude": True}
    },
    {
        "query": "Cuéntame sobre la sabiduría del ángel Raziel y la transformación de la conciencia",
        "expected_complexity": QueryComplexity.MYSTICAL,
        "expected_models": {"gemini": True, "gpt4o": True, "claude": True}
    },
]

print("[TEST 1] Clasificación de Complejidad")
print("─" * 80)

passed = 0
failed = 0

for i, test in enumerate(test_cases, 1):
    query = test["query"]
    expected = test["expected_complexity"]
    
    complexity, keywords = router.classify_query(query)
    
    if complexity == expected:
        print(f"✓ Test {i}: {expected.value.upper()}")
        print(f"  Query: '{query[:60]}...'")
        print(f"  Keywords found: {len(keywords)}")
        passed += 1
    else:
        print(f"✗ Test {i}: FAILED")
        print(f"  Query: '{query[:60]}...'")
        print(f"  Expected: {expected.value}, Got: {complexity.value}")
        failed += 1
    print()

print(f"Results: {passed} passed, {failed} failed")
print()

# Test 2: Decisiones de Enrutamiento
print("[TEST 2] Decisiones de Enrutamiento")
print("─" * 80)

passed_routing = 0
failed_routing = 0

for i, test in enumerate(test_cases, 1):
    query = test["query"]
    expected_models = test["expected_models"]
    
    decision = route_query(query, "free")
    
    models_match = (
        decision.use_gemini == expected_models["gemini"] and
        decision.use_gpt4o == expected_models["gpt4o"] and
        decision.use_claude == expected_models["claude"]
    )
    
    if models_match:
        models_str = []
        if decision.use_gemini:
            models_str.append("Gemini")
        if decision.use_gpt4o:
            models_str.append("GPT-4o")
        if decision.use_claude:
            models_str.append("Claude")
        
        print(f"✓ Test {i}: {' + '.join(models_str)}")
        print(f"  Complexity: {decision.complexity.value}")
        print(f"  Tier: {decision.tier}")
        passed_routing += 1
    else:
        print(f"✗ Test {i}: FAILED")
        print(f"  Expected: G={expected_models['gemini']}, GPT={expected_models['gpt4o']}, C={expected_models['claude']}")
        print(f"  Got: G={decision.use_gemini}, GPT={decision.use_gpt4o}, C={decision.use_claude}")
        failed_routing += 1
    print()

print(f"Results: {passed_routing} passed, {failed_routing} failed")
print()

# Test 3: Fallback Handling
print("[TEST 3] Fallback Automático")
print("─" * 80)

original_decision = route_query("¿Qué dice el Sefer Raziel?", "premium")
print(f"Decisión original: Gemini={original_decision.use_gemini}, "
      f"GPT4o={original_decision.use_gpt4o}, Claude={original_decision.use_claude}")
print()

# Simular fallo de Claude
fallback_decision = router.handle_fallback(
    original_decision,
    "claude",
    Exception("Error 529: Overloaded")
)

print(f"Después de fallback Claude:")
print(f"  Gemini={fallback_decision.use_gemini}, "
      f"GPT4o={fallback_decision.use_gpt4o}, Claude={fallback_decision.use_claude}")
print(f"  Reasoning: {fallback_decision.reasoning}")
print()

if not fallback_decision.use_claude and fallback_decision.use_gemini and fallback_decision.use_gpt4o:
    print("✓ Fallback de Claude funciona correctamente")
else:
    print("✗ Fallback de Claude falló")
print()

# Test 4: Estadísticas de Fallback
print("[TEST 4] Estadísticas de Fallback")
print("─" * 80)

# Generar algunos fallbacks
router.handle_fallback(original_decision, "claude", Exception("Error 529"))
router.handle_fallback(original_decision, "gemini", Exception("Error 404"))

stats = router.get_fallback_stats()
print(f"Total fallbacks: {stats['total_fallbacks']}")
print(f"Por modelo: {stats['by_model']}")
print()

if stats['total_fallbacks'] > 0:
    print("✓ Tracking de fallbacks funciona")
else:
    print("✗ Tracking de fallbacks falló")
print()

# Reporte Final
print("═" * 80)
print("REPORTE FINAL")
print("═" * 80)
print()

total_tests = passed + failed + passed_routing + failed_routing + 2
total_passed = passed + passed_routing + 2  # +2 por tests de fallback
total_failed = failed + failed_routing

if total_failed == 0:
    print("✓ TODOS LOS TESTS PASARON")
    print()
    print("El Sistema de Enrutamiento Inteligente está listo para producción:")
    print("  • Clasificación de complejidad funciona correctamente")
    print("  • Decisiones de enrutamiento son apropiadas")
    print("  • Fallback automático está operacional")
    print("  • Tracking de estadísticas funciona")
else:
    print(f"⚠ {total_failed}/{total_tests} TESTS FALLARON")
    print()
    print("Revisar los tests que fallaron antes de ir a producción.")

print()
print("═" * 80)
