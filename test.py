import pandas as pd

df = pd.DataFrame({
    "id": ["a", "b", "c"],
    "error": [False, True, False],
    "valor": [10, 20, 30],
})

print("--- df ---")
print(df.to_string())

print("\n--- df['error'] (una columna = Serie) ---")
print(df["error"].to_string())
print(type(df["error"]))

print("\n--- ~df['error'] ---")
mask = ~df["error"]
print(mask.to_string())

print("\n--- df[mask]: el mismo corchete, con booleanos dentro ---")
print(df[mask].to_string())

print("\n--- df[[True, False, True]]: una lista de booleanos a mano hace lo mismo ---")
print(df[[True, False, True]].to_string())

print("\n--- el corchete según lo que le pongas ---")
print("df['id'] (texto)           ->", type(df["id"]).__name__)
print("df[['id','valor']] (lista) ->", type(df[["id", "valor"]]).__name__, df[["id", "valor"]].shape)
print("df[mask] (booleanos)       ->", type(df[mask]).__name__, df[mask].shape)

print("\n--- ~['error'] sin df ---")
try:
    ~["error"]
except TypeError as e:
    print("TypeError:", e)

print("\n--- ~'error' sin df ni lista ---")

print("Sin doble corchete")
print(df["error"])
print("Con doble corchete")
print(df[["error"]])