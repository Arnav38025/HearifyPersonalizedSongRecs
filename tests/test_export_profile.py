import json,unittest
from hearlike import export,profile,similarity
from tests.test_similarity import vec
class Track:
    title="Song | One";artist="Artist";album="Album";genre="R&B";store_url="https://example.com/song";preview_url="https://example.com/p.m4a"
class TestExportProfile(unittest.TestCase):
    def setUp(self): self.ranked=similarity.rank(vec(),[(Track(),vec(tempo=104))])
    def test_profile(self):
        p=profile.summarize_pool(vec(),[vec(tempo=80),vec(tempo=100),vec(tempo=140,tonic=7)])
        self.assertEqual(p["count"],3);self.assertEqual(p["same_key"],2);self.assertAlmostEqual(p["tempo"]["seed_percentile"],50)
    def test_exports(self):
        self.assertIn("camelot",export.export_results(self.ranked,"csv"))
        self.assertEqual(json.loads(export.export_results(self.ranked,"json"))["results"][0]["artist"],"Artist")
        self.assertIn("Song \\| One",export.export_results(self.ranked,"markdown"))
        m3u=export.export_results(self.ranked,"m3u");self.assertIn("30-second previews",m3u);self.assertIn("p.m4a",m3u)
        with self.assertRaises(ValueError): export.export_results(self.ranked,"xml")
