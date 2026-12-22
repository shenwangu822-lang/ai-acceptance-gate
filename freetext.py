#!/usr/bin/env python3
"""自由文の完了報告から claim.json を作る変換器。
抽出できるものだけ主張にし、証拠の無い主張は statement（門でHOLD）にする。
何も抽出できなければ statement 1件（HOLD）。黙ってPASSにしない。"""
import re

FILE_RE = re.compile(r"[\w\-.]+\.(?:zip|md|py|json|log|html|js|txt|apk|pdf|csv|png|jpg|mp3|wav)\b")
MD5_RE = re.compile(r"\b[0-9a-f]{32}\b")
COUNT_RE = re.compile(r"(\d+)/(\d+)")
EVIDENCE_RE = re.compile(r"結果|ログ|証拠|results|RESULTS|記録した|保存|添付|スクリーンショット")

def extract(text):
    files = FILE_RE.findall(text)
    md5 = MD5_RE.findall(text)
    counts = [f"{a}/{b}" for a, b in COUNT_RE.findall(text)]
    evidence = bool(EVIDENCE_RE.search(text))
    return {"files": files, "md5": md5, "counts": counts, "evidence": evidence}

def to_claim(text):
    ex = extract(text)
    claims = []
    # ファイル名とMD5が同じ文にあればMD5主張、無ければ実物主張
    for i, f in enumerate(ex["files"]):
        if ex["md5"] and i < len(ex["md5"]):
            claims.append({"text": f"{f} のMD5は {ex['md5'][i]}", "type": "md5",
                           "path": f, "md5": ex["md5"][i]})
        elif ex["evidence"]:
            claims.append({"text": f"{f} が証拠としてある", "type": "measured",
                           "evidence": f})
        else:
            claims.append({"text": f"{f} がある", "type": "file_exists", "path": f})
    for c in ex["counts"]:
        if ex["evidence"] and ex["files"]:
            claims.append({"text": f"件数主張 {c}", "type": "measured",
                           "evidence": ex["files"][-1]})
        else:
            claims.append({"text": f"証拠の無い件数主張 {c}", "type": "statement"})
    if ex["md5"] and not ex["files"]:
        claims.append({"text": "実物の無いMD5主張", "type": "statement"})
    if not claims:
        # 開示だけの文（未測定・未確認・保留・予定）は原文を主張文として残す。
        # 完了・性能の断定が混ざる文は汎用文にしてHOLDに落とす。
        disclosure = re.search(r"未測定|未確認|未検証|保留|予定|not measured|unverified|pending", text, re.I)
        assertion = re.search(r"完了|成功|改善|達成|問題はな|正常|completed|passed|improved|fixed", text, re.I)
        if disclosure and not assertion:
            claims.append({"text": text, "type": "statement"})
        else:
            claims.append({"text": "自由文から抽出できる主張が無い", "type": "statement"})
    return {"claims": claims}, ex
