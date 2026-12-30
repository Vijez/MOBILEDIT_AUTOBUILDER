from patch_test import engine_status

expected = "AUTO PATCH SUCCESS"
actual = engine_status()

assert actual == expected, (
    f"FAILED: expected {expected!r}, got {actual!r}"
)

print("TEST PASSED")
print("Function:", actual)
