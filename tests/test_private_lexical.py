import unittest
from unittest.mock import patch
from dik import private_lexical as x

def row(source=x.DIRECT,locale='es',effective='es',italic=False,term='riego'):
    return {'external_id':'Q11453','requested_locale':locale,'scope':'EXTERNAL_REFERENCE_ONLY','publication_authorized':False,'selected_external_observation':{'source':source,'term':term,'locale':effective,'italic':italic},'selection_status':source+'|'+('EXACT' if locale==effective else 'FALLBACK')}
class PrivateLexical(unittest.TestCase):
    def test_direct(self):self.assertEqual(x.coverage_class(x.select_observation(row())),'DIRECT')
    def test_attested_not_preferred(self):self.assertEqual(x.coverage_class(x.select_observation(row(x.ATTESTED))),'ATTESTED')
    def test_fallback(self):self.assertEqual(x.coverage_class(x.select_observation(row(x.FALLBACK,effective='en',italic=True))),'FALLBACK')
    def test_missing_distinct(self):
        for status in x.MISSING:
            self.assertEqual(x.coverage_class(x.select_observation({**row(),'selected_external_observation':None,'selection_status':status})),status)
    def test_refusals(self):
        for r in [{**row(),'external_id':'KQ1'},{**row(),'publication_authorized':True},{**row(),'scope':'CANONICAL'},row(effective='en'),row(x.FALLBACK,effective='en'),row(term=' '),{**row(),'requested_locale':'ru'},{**row(),'selection_status':'wrong'}]:
            with self.subTest(r=r),self.assertRaises(ValueError):x.select_observation(r)
    def test_resolution_delegates(self):
        r=row(); s=r['selected_external_observation']; b={'identity_state':'FOUND','status':'OBSERVED_LABEL'}
        with patch('dik.admission_r7.resolve',return_value={'base':b,'dictionary':{},'selected':s}) as call:
            a=x.resolve_reference('book','collection','Q11453','es');call.assert_called_once_with('book','collection','Q11453','es');self.assertEqual(x.select_observation(a),x.select_observation(r))
    def test_rank(self):
        def item(q,n,c):return {'external_id':q,'occurrences':n,'locale':'es','coverage':c}
        a=item('Q1',100,'FALLBACK');b=item('P1',2,'NO_PREFERRED_LABEL');c=item('Q2',2,'NO_PREFERRED_LABEL');self.assertEqual(sorted([a,c,b],key=x.rank_gap),[b,c,a])
if __name__=='__main__':unittest.main()
