import unittest

from nasolve.residue_aliases import LigandCodeError, resolve_ligand, resolve_pair


VALID = {"1AP", "DT", "DA", "A", "A1AAZ", "DE", "DF", "S6G", "5IU", "C38"}


class ResidueAliasTests(unittest.TestCase):
    def test_aliases_are_case_sensitive(self):
        self.assertEqual(resolve_ligand("D", VALID).ligand_code, "1AP")
        self.assertEqual(resolve_ligand("A", VALID).ligand_code, "DA")
        self.assertEqual(resolve_ligand("rA", VALID).ligand_code, "A")

    def test_literal_code_is_allowed_when_known(self):
        resolved = resolve_ligand("5IU", VALID)
        self.assertEqual(resolved.ligand_code, "5IU")
        self.assertFalse(resolved.used_alias)

    def test_f_defaults_to_df_while_a1aaz_remains_explicit(self):
        self.assertEqual(resolve_ligand("F", VALID).ligand_code, "DF")
        self.assertEqual(resolve_ligand("A1AAZ", VALID).ligand_code, "A1AAZ")

    def test_e_uses_curated_de_identity(self):
        self.assertEqual(resolve_ligand("E", VALID).ligand_code, "DE")

    def test_q_uses_curated_s6g_identity(self):
        self.assertEqual(resolve_ligand("Q", VALID).ligand_code, "S6G")

    def test_iodo_aliases_use_official_dna_components(self):
        self.assertEqual(resolve_ligand("iC", VALID).ligand_code, "C38")
        self.assertEqual(resolve_ligand("iU", VALID).ligand_code, "5IU")

    def test_db_placeholder_uses_reviewed_deoxy_isoguanine_identity(self):
        valid={'DB','IGU','IG'}
        result=resolve_ligand('DB',valid)
        self.assertEqual((result.token,result.ligand_code,result.used_alias),('DB','IGU',True))
        self.assertEqual(resolve_ligand('B',valid).ligand_code,'IGU')
        self.assertEqual(resolve_ligand('rB',valid).ligand_code,'IG')

    def test_ordered_pair(self):
        first, second = resolve_pair("D:T", VALID)
        self.assertEqual((first.ligand_code, second.ligand_code), ("1AP", "DT"))

    def test_unknown_literal_is_rejected(self):
        with self.assertRaisesRegex(LigandCodeError, "Unknown ligand code"):
            resolve_ligand("NOPE", VALID)


if __name__ == "__main__":
    unittest.main()
