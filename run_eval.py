import argparse
import json
import time
from datetime import datetime
from pathlib import Path

import pandas as pd

import llm
from prompts import CLASSIFIER_SYSTEM_PROMPT, build_classify_prompt
from schemas import TicketClassification

EVALS_DIR= Path(__file__).parent / "evals"
CASES_PATH= EVALS_DIR / "cases.json"
RESULTS_DIR = EVALS_DIR / "results"
CHECKS = ["category_ok","priority_ok","needs_human_ok","all_ok"]

def classify_with_retry(text:str, retries: int =3, wait:float = 20.0):
    for attempt in range(1,retries+1):
        try:
            return llm.generate_structured(
                prompt=build_classify_prompt(text),
                schema=TicketClassification,
                system_prompt=CLASSIFIER_SYSTEM_PROMPT
            )
        except Exception as exc:
            print(f"   intento {attempt}/{retries} falló: {type(exc).__name__}: {str(exc)[:200]}")
            if attempt == retries:
                return None
            time.sleep(wait*attempt)

def run(delay: float, limit: int | None)-> pd.DataFrame:
    cases= json.loads(CASES_PATH.read_text(encoding="utf-8"))
    if limit:
        cases= cases[:limit]

    rows= []
    for i, case in enumerate(cases, start=1):
        print(f"[{i}/{len(cases)}] {case['id']}")
        result = classify_with_retry(case["ticket_text"])
        row={
            "id": case ["id"],
            "tag":case ["tag"],
            "expected_category": case["expected_category"],
            "expected_priority": case["expected_priority"],
            "expected_needs_human": case["expected_needs_human"],
            "error": result is None,
            "got_category":None,
            "got_priority": None,
            "got_needs_human":None,
            "total_tokens":None
        }
        if result is not None:
            row["got_category"]=result.data.category
            row["got_priority"]= result.data.priority
            row["got_needs_human"]= result.data.needs_human
            row["total_tokens"]= result.total_tokens
        rows.append(row)
        time.sleep(delay)
    return pd.DataFrame(rows)

def score(df: pd.DataFrame)-> pd.DataFrame:
    scored= df[~df["error"]].copy()
    scored["category_ok"]= scored["got_category"]== scored["expected_category"]
    scored["priority_ok"]= scored["got_priority"]== scored["expected_priority"]
    scored["needs_human_ok"]= scored["got_needs_human"]== scored["expected_needs_human"]
    scored["all_ok"]= scored[["category_ok","priority_ok","needs_human_ok"]].all(axis=1)
    return scored

def report(df: pd.DataFrame, scored: pd.DataFrame)->None:
    print(f"\n Casos: {len(df)} | con error del proveedor: {int(df["error"].sum())}")
    if scored.empty:
        print("No hay respuestas por evaluar")
        return
    print("\nPrecision global (%):")
    print((scored[CHECKS].mean()*100).round(1).to_string())

    print("\nPrecision por tipo de caso (%):")
    print((scored.groupby("tag")[CHECKS].mean()*100).round(1).to_string())

    failures = scored [~scored["all_ok"]]
    if failures.empty:
        print("\nSin fallos.")
        return
    print("\nFallos:")
    cols = ["id","expected_category","got_category","expected_priority","got_priority","expected_needs_human","got_needs_human"]
    print(failures[cols].to_string(index=False))

def main()->None:
    parser = argparse.ArgumentParser(description="Evalua el clasificador de tickets")
    parser.add_argument("--delay",type=float,default=13.0, help="Segundos entre llamadas (límite de nivel gratuito)")
    parser.add_argument("--limit",type=int,default=None, help="Usa solo los primeros N casos")
    args = parser.parse_args()

    df = run(args.delay, args.limit)
    scored = score(df)
    report(df,scored)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path= RESULTS_DIR / f"eval_{stamp}.csv"
    df.to_csv(path, index=False)
    print(f"\nResultados guardados en {path}")

if __name__=="__main__":
    main()