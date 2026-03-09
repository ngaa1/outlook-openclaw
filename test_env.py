import sys
print("Python executable:", sys.executable)
print("Python version:", sys.version)
print("\nModule search paths:")
for path in sys.path:
    print(f"  - {path}")

print("\nTrying to import msgraph-core...")
try:
    from msgraph_core import GraphClientFactory, AzureIdentityAuthenticationProvider
    print("✓ msgraph-core imported successfully")
except ImportError as e:
    print(f"✗ Import error: {e}")

print("\nTrying to import other modules...")
try:
    import azure.identity
    print("✓ azure.identity imported successfully")
except ImportError as e:
    print(f"✗ azure.identity import error: {e}")

try:
    import openai
    print("✓ openai imported successfully")
except ImportError as e:
    print(f"✗ openai import error: {e}")

try:
    import rich
    print("✓ rich imported successfully")
except ImportError as e:
    print(f"✗ rich import error: {e}")
