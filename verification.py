"""Deterministic verification gates: provenance ledger, SI unit and
dimension checks, independent re-calculation gate, artefact scans.
Standard-library only; no model calls."""
from __future__ import annotations
import csv, hashlib, io, json, math, re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Iterable, Sequence
_DIM0=(0,0,0,0,0,0,0)
def _dim(*pairs):
 v=list(_DIM0)
 for i,e in pairs: v[i]=e
 return tuple(v)
UNITS={
 "m":(1.0,_dim((0,1))),"mm":(1e-3,_dim((0,1))),"cm":(1e-2,_dim((0,1))),
 "km":(1e3,_dim((0,1))),"um":(1e-6,_dim((0,1))),"nm":(1e-9,_dim((0,1))),
 "in":(0.0254,_dim((0,1))),"ft":(0.3048,_dim((0,1))),
 "kg":(1.0,_dim((1,1))),"g":(1e-3,_dim((1,1))),"mg":(1e-6,_dim((1,1))),
 "t":(1e3,_dim((1,1))),"s":(1.0,_dim((2,1))),"ms":(1e-3,_dim((2,1))),
 "min":(60.0,_dim((2,1))),"h":(3600.0,_dim((2,1))),
 "A":(1.0,_dim((3,1))),"mA":(1e-3,_dim((3,1))),"K":(1.0,_dim((4,1))),
 "mol":(1.0,_dim((5,1))),"cd":(1.0,_dim((6,1))),
 "Hz":(1.0,_dim((2,-1))),"rpm":(1/60.0,_dim((2,-1))),
 "N":(1.0,_dim((0,1),(1,1),(2,-2))),"kN":(1e3,_dim((0,1),(1,1),(2,-2))),
 "Pa":(1.0,_dim((0,-1),(1,1),(2,-2))),"kPa":(1e3,_dim((0,-1),(1,1),(2,-2))),
 "MPa":(1e6,_dim((0,-1),(1,1),(2,-2))),"GPa":(1e9,_dim((0,-1),(1,1),(2,-2))),
 "bar":(1e5,_dim((0,-1),(1,1),(2,-2))),
 "J":(1.0,_dim((0,2),(1,1),(2,-2))),"kJ":(1e3,_dim((0,2),(1,1),(2,-2))),
 "W":(1.0,_dim((0,2),(1,1),(2,-3))),"kW":(1e3,_dim((0,2),(1,1),(2,-3))),
 "V":(1.0,_dim((0,2),(1,1),(2,-3),(3,-1))),
 "ohm":(1.0,_dim((0,2),(1,1),(2,-3),(3,-2))),
 "L":(1e-3,_dim((0,3))),"mL":(1e-6,_dim((0,3))),
 "rad":(1.0,_DIM0),"deg":(math.pi/180.0,_DIM0),"":(1.0,_DIM0),
 "-":(1.0,_DIM0),"%":(0.01,_DIM0)}
_TOKEN=re.compile(r"^([A-Za-z%]+)(?:\^(-?\d+)|(-?\d+))?$")
@dataclass(frozen=True)
class Quantity:
 value: float
 unit: str=""
 @property
 def si_value(self): return self.value*parse_unit(self.unit)[0]
 @property
 def dimension(self): return parse_unit(self.unit)[1]
 def to(self,unit):
  f,d=parse_unit(unit)
  if d!=self.dimension: raise ValueError(f"dimension mismatch {self.unit!r}->{unit!r}")
  return Quantity(self.si_value/f,unit)
def parse_unit(unit):
 u=(unit or "").strip().replace(" ","").replace("**","^")
 u=u.replace("(","").replace(")","")
 if u in UNITS: return UNITS[u]
 factor=1.0; dim=list(_DIM0); sign=1
 for part in re.split(r"([*/])",u):
  if part=="*": sign=1; continue
  if part=="/": sign=-1; continue
  if not part: continue
  m=_TOKEN.match(part)
  if not m or m.group(1) not in UNITS:
   raise ValueError(f"unknown unit token {part!r} in {unit!r}")
  bf,bd=UNITS[m.group(1)]; exp=int(m.group(2) or m.group(3) or 1)*sign
  factor*=bf**exp
  for i in range(7): dim[i]+=bd[i]*exp
 return factor,tuple(dim)
def dimensions_match(a,b): return parse_unit(a)[1]==parse_unit(b)[1]
@dataclass
class LedgerEntry:
 name: str
 value: object
 unit: str
 source: str
 method: str
 previous_hash: str=""
 entry_hash: str=""
 def compute_hash(self):
  keys=("name","value","unit","source","method","previous_hash")
  payload=json.dumps({k:getattr(self,k) for k in keys},sort_keys=True,default=str)
  return hashlib.sha256(payload.encode()).hexdigest()
@dataclass
class ProvenanceLedger:
 entries: list=field(default_factory=list)
 def add(self,name,value,unit,source,method):
  prev=self.entries[-1].entry_hash if self.entries else "GENESIS"
  e=LedgerEntry(name,value,unit,source,method,prev)
  e.entry_hash=e.compute_hash(); self.entries.append(e); return e
 def verify_chain(self):
  prev="GENESIS"
  for e in self.entries:
   if e.previous_hash!=prev or e.entry_hash!=e.compute_hash(): return False
   prev=e.entry_hash
  return True
 def missing_provenance(self):
  return [e.name for e in self.entries if not str(e.source).strip() or not str(e.method).strip()]
 def to_markdown(self):
  rows=["| quantity | value | unit | source | method |","|---|---:|---|---|---|"]
  for e in self.entries:
   rows.append(f"| {e.name} | {e.value} | {e.unit} | {e.source} | {e.method} |")
  return chr(10).join(rows)
 def to_json(self): return json.dumps([asdict(e) for e in self.entries],indent=2)
@dataclass
class GateResult:
 passed: bool
 checks: list=field(default_factory=list)
 failures: list=field(default_factory=list)
 def summary(self):
  lines=["verification gate: "+("PASS" if self.passed else "FAIL")]
  lines+=["  ok: "+c for c in self.checks]
  lines+=["  FAIL: "+f for f in self.failures]
  return chr(10).join(lines)
def recalculation_gate(primary,independent,rel_tol=0.02,abs_tol=1e-12):
 r=GateResult(True)
 try:
  if primary.dimension!=independent.dimension:
   return GateResult(False,failures=[f"dimension mismatch {primary.unit!r} vs {independent.unit!r}"])
 except ValueError as exc:
  return GateResult(False,failures=[str(exc)])
 a,b=primary.si_value,independent.si_value
 if not (math.isfinite(a) and math.isfinite(b)):
  return GateResult(False,failures=["non-finite value in gate"])
 rel=abs(a-b)/max(abs(a),abs(b),abs_tol)
 r.checks.append(f"primary={a:.6g} SI independent={b:.6g} SI rel_diff={rel:.3%} tol={rel_tol:.3%}")
 if rel>rel_tol and abs(a-b)>abs_tol:
  r.passed=False; r.failures.append("independent re-calculation disagrees beyond tolerance")
 if a and b and abs(math.log10(abs(a/b)))>=1:
  r.passed=False; r.failures.append("order-of-magnitude disagreement (possible unit-prefix error)")
 return r
_BAD=re.compile(r"(?i)\b(nan|inf|infinity)\b")
def scan_text_artefact(text,name="artefact"):
 if not text.strip(): return GateResult(False,failures=[name+" is empty"])
 hits=_BAD.findall(text)
 if hits: return GateResult(False,failures=[f"{name} contains {len(hits)} NaN/Inf token(s)"])
 return GateResult(True,checks=[name+": non-empty, no NaN/Inf tokens"])
def scan_csv(text,required_columns=(),name="csv"):
 r=scan_text_artefact(text,name)
 try: rows=list(csv.DictReader(io.StringIO(text)))
 except csv.Error as exc: return GateResult(False,failures=[f"{name}: {exc}"])
 if not rows:
  r.passed=False; r.failures.append(name+" has no data rows"); return r
 cols=list(rows[0].keys()); missing=[c for c in required_columns if c not in cols]
 if missing:
  r.passed=False; r.failures.append(f"{name} missing columns {missing}; has {cols}")
 else: r.checks.append(f"{name}: {len(rows)} rows, columns {cols}")
 return r
def scan_files(paths,root="."):
 r=GateResult(True)
 for p in paths:
  fp=Path(root)/p
  if not fp.is_file(): r.passed=False; r.failures.append("missing file "+str(p))
  elif fp.stat().st_size==0: r.passed=False; r.failures.append("empty file "+str(p))
  else: r.checks.append(f"{p}: {fp.stat().st_size} bytes")
 return r
def combine(results):
 out=GateResult(True)
 for r in results:
  out.passed=out.passed and r.passed; out.checks+=r.checks; out.failures+=r.failures
 return out
