import unittest
from hearlike import similarity
from hearlike.cli import parse_weights
from tests.test_similarity import vec

class Track:
    def __init__(self,title,artist): self.title,self.artist=title,artist

class TestRanking(unittest.TestCase):
    def test_weights_normalize_and_validate(self):
        self.assertAlmostEqual(sum(similarity.normalize_weights({"tempo":2,"key":1}).values()),1)
        for bad in ({"nope":1},{"tempo":-1},{"tempo":0}):
            with self.assertRaises(ValueError): similarity.normalize_weights(bad)
        self.assertAlmostEqual(parse_weights("tempo=3,key=1")["tempo"],.75)
    def test_custom_weights_change_winner(self):
        seed=vec(); tempo=vec(tonic=6,mode="minor"); key=vec(tempo=150)
        pool=[(Track("tempo","a"),tempo),(Track("key","b"),key)]
        self.assertEqual(similarity.rank(seed,pool,weights={"tempo":1})[0][0].title,"tempo")
        self.assertEqual(similarity.rank(seed,pool,weights={"key":1})[0][0].title,"key")
    def test_breakdown_shares(self):
        b=similarity.score_breakdown({"tempo":1,"key":0,"timbre":0,"energy":0,"brightness":0})
        self.assertEqual(b["tempo"]["share_of_distance"],1)
        self.assertTrue(all(v["share_of_distance"]==0 for v in similarity.score_breakdown({k:0 for k in similarity.WEIGHTS}).values()))
    def test_mmr_avoids_near_duplicate(self):
        seed=vec()
        pool=[(Track("best","a"),vec(tempo=101)),(Track("clone","b"),vec(tempo=101.1)),
              (Track("different","c"),vec(tempo=112,energy=.16,bright=3000))]
        plain=[x[0].title for x in similarity.rank(seed,pool)]
        diverse=[x[0].title for x in similarity.rank(seed,pool,diversity=.8)]
        self.assertEqual(plain[1],"clone"); self.assertEqual(diverse[1],"different")
    def test_artist_cap_backfills(self):
        pool=[(Track("a1","Same"),vec(tempo=101)),(Track("a2","same"),vec(tempo=102)),(Track("b","Other"),vec(tempo=120))]
        self.assertEqual([x[0].title for x in similarity.rank(vec(),pool,limit=2,max_per_artist=1)],["a1","b"])
    def test_camelot_and_transition(self):
        self.assertEqual(similarity.camelot_code(vec(tonic=0)),"8B")
        self.assertEqual(similarity.camelot_code(vec(tonic=9,mode="minor")),"8A")
        self.assertEqual(similarity.harmonic_relation(vec(tonic=0),vec(tonic=9,mode="minor")),"relative major/minor")
        t=similarity.tempo_transition(140,72); self.assertEqual(t["multiplier"],2)
    def test_sequence_starts_nearest(self):
        ranked=similarity.rank(vec(),[(Track("far","a"),vec(tempo=150,energy=.5)),(Track("near","b"),vec(tempo=103))])
        self.assertEqual(similarity.sequence_tracks(vec(),list(reversed(ranked)))[0][0].title,"near")
