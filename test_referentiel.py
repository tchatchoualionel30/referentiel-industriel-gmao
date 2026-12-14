from collections import Counter
import unittest
from io_local import read,OUT,DATA
from referentiel import build,proposals,site_at


class Inventaire(unittest.TestCase):
    def setUp(self):
        self.model=build()
        self.rows=self.model['rows']
        self.example=read('decisions_exemple')[0]

    def test_temoins(self):
        self.assertEqual(len(self.rows),200)
        self.assertEqual(Counter(x['statut'] for x in self.rows[:100]),{'Apparié':92,'Isolé':5,'Ambigu':3})
        self.assertEqual(self.rows[0]['serie'],'00000001')
        self.assertEqual(self.rows[19]['designation'],self.rows[20]['designation'])
        self.assertNotEqual(self.rows[19]['id_gmao'],self.rows[20]['id_gmao'])
        self.assertNotEqual(self.rows[19]['site'],self.rows[20]['site'])
        self.assertEqual(len(self.rows[98]['candidats']),3)
        self.assertFalse(self.rows[98]['id_gmao'])

    def test_transfert(self):
        movements=self.model['mouvements']['GM-0002']
        self.assertEqual(site_at('E1',movements,'2026-06-14'),'N1')
        self.assertEqual(site_at('E1',movements,'2026-06-15'),'E1')
        self.assertEqual([x['site'] for x in self.model['historique']['GM-0002']],['Nord','Est'])
        self.assertEqual(len(self.model['orphelins']),1)

    def test_validation(self):
        self.assertEqual(proposals(self.model),[])
        self.assertEqual(len(proposals(self.model,[self.example])),1)
        for patch in [{'decision':'Attente'},{'preuve':''},{'id_gmao':'GM-9900'},
                      {'reference':'ERP-0099','id_gmao':'GM-0020'}]:
            with self.assertRaises(ValueError):
                proposals(self.model,[{**self.example,**patch}])

    def test_journal(self):
        self.assertEqual(len(read('journal',OUT)),200)
        self.assertEqual(len(read('a_instruire',OUT)),16)
        self.assertEqual(read('modifications',OUT),[])
        self.assertEqual(len(read('simulation_avec_visa',OUT)),1)

    def test_rejeu_sans_ecriture(self):
        before={p:p.read_bytes() for p in DATA.glob('*csv')}
        self.assertEqual(self.model,build())
        proposals(self.model,[self.example])
        self.assertEqual(before,{p:p.read_bytes() for p in DATA.glob('*csv')})
