import sys, unittest
sys.path.insert(0,'.')
from verification import *
class TestUnits(unittest.TestCase):
 def test_mm_to_m(self): self.assertAlmostEqual(Quantity(1000,'mm').to('m').value,1.0)
 def test_kn_to_n(self): self.assertAlmostEqual(Quantity(2.5,'kN').to('N').value,2500)
 def test_density_dim(self): self.assertTrue(dimensions_match('kg/m^3','g/cm^3'))
 def test_pressure_dim(self): self.assertTrue(dimensions_match('MPa','N/mm^2'))
 def test_velocity_dim(self): self.assertTrue(dimensions_match('km/h','m/s'))
 def test_mismatch_raises(self):
  with self.assertRaises(ValueError): Quantity(1,'m').to('kg')
 def test_unknown_unit(self):
  with self.assertRaises(ValueError): parse_unit('furlong')
class TestLedger(unittest.TestCase):
 def test_chain(self):
  led=ProvenanceLedger(); led.add('rho',7850,'kg/m^3','data.csv:2','read')
  led.add('g',9.81,'m/s^2','assumption','standard gravity')
  self.assertTrue(led.verify_chain()); self.assertEqual(led.missing_provenance(),[])
 def test_tamper_detected(self):
  led=ProvenanceLedger(); led.add('x',1,'m','a','b'); led.entries[0].value=2
  self.assertFalse(led.verify_chain())
 def test_missing(self):
  led=ProvenanceLedger(); led.add('x',1,'m','','')
  self.assertEqual(led.missing_provenance(),['x'])
class TestGate(unittest.TestCase):
 def test_agree(self): self.assertTrue(recalculation_gate(Quantity(2.5,'kN'),Quantity(2500,'N')).passed)
 def test_disagree(self): self.assertFalse(recalculation_gate(Quantity(100,'N'),Quantity(120,'N')).passed)
 def test_unit_prefix_slip(self): self.assertFalse(recalculation_gate(Quantity(5,'m'),Quantity(5,'mm')).passed)
 def test_dimension_mismatch(self): self.assertFalse(recalculation_gate(Quantity(5,'m'),Quantity(5,'kg')).passed)
 def test_nan_scan(self): self.assertFalse(scan_text_artefact('a,b\n1,NaN').passed)
 def test_csv_schema(self):
  self.assertTrue(scan_csv('x,y\n1,2',['x','y']).passed)
  self.assertFalse(scan_csv('x\n1',['x','y']).passed)
 def test_empty(self): self.assertFalse(scan_text_artefact('  ').passed)
if __name__=='__main__': unittest.main(verbosity=2)
