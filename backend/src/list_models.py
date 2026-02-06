from google import genai

API_KEY = "AIzaSyAMUGiL6obwXFtpS3rFyb1wWynKWgRREJ8"

client = genai.Client(api_key=API_KEY)

print("=" * 60)
print("LISTING ALL AVAILABLE MODELS WITH YOUR API KEY")
print("=" * 60)

try:
    models = client.models.list()
    
    print(f"\nFound {len(list(models))} models\n")
    
    models = client.models.list()  # List again since iterator was consumed
    for model in models:
        print(f"Model Name: {model.name}")
        print(f"Display Name: {model.display_name}")
        print(f"Description: {model.description[:100]}..." if len(model.description) > 100 else f"Description: {model.description}")
        print("-" * 60)
        
except Exception as e:
    print(f"Error listing models: {e}")
    print("\nTrying alternative method with old package...")
    
    # Fallback to old package
    import google.generativeai as genai_old
    genai_old.configure(api_key=API_KEY)
    
    print("\nModels from old package:")
    for m in genai_old.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"✓ {m.name}")