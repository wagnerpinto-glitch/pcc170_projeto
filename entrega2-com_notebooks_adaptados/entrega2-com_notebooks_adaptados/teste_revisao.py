import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.formula.api import ols
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.anova import anova_lm


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "dados"


class RevisaoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fat = pd.read_csv(DATA / "df_factorial.csv")
        cls.fit = ols("Delta_GPA ~ A*B*C", cls.fat).fit()
        cls.effects = pd.read_csv(DATA / "efeitos_ic.csv", index_col=0)

    def test_decomposicao_global(self):
        model = pd.read_csv(DATA / "decomposicao_global.csv").iloc[0]
        self.assertAlmostEqual(model.sst, ((self.fat.Delta_GPA - self.fat.Delta_GPA.mean()) ** 2).sum())
        self.assertAlmostEqual(model.sse, np.square(self.fit.resid).sum())
        self.assertAlmostEqual(model.sst, model.ssr + model.sse)
        self.assertAlmostEqual(model.fracao_residual, 1 - self.fit.rsquared)
        self.assertNotIn("pct_var_bruta", self.effects.columns)

    def test_residuos_individuais_e_replicas_sao_distintos(self):
        diag = pd.read_csv(DATA / "diagnostico_individual.csv").iloc[0]
        individual = stats.shapiro(self.fit.resid)
        replicas = pd.read_csv(DATA / "replicas.csv")
        bootstrap = stats.shapiro(ols("Y ~ A*B*C", replicas).fit().resid)
        self.assertAlmostEqual(diag.shapiro_individual_p, individual.pvalue)
        self.assertLess(individual.pvalue, 0.05)
        self.assertGreater(bootstrap.pvalue, 0.05)
        checks = pd.read_csv(DATA / "validacao.csv").checagem.tolist()
        self.assertTrue(any("resíduos individuais" in c for c in checks))
        self.assertTrue(any("resíduos das médias bootstrap" in c for c in checks))

    def test_celulas_contrastes_e_holm(self):
        summary = pd.read_csv(DATA / "diagnostico_celulas.csv", index_col="celula")
        grouped = self.fat.groupby("celula").Delta_GPA
        np.testing.assert_array_equal(summary.n, grouped.size())
        np.testing.assert_allclose(summary.media, grouped.mean())
        self.assertAlmostEqual(summary.fracao_sse.sum(), 1)
        expected_cells = [(a, b, c) for c in (-1, 1) for b in (-1, 1) for a in (-1, 1)]
        for i, levels in enumerate(expected_cells, 1):
            self.assertEqual(
                set(map(tuple, self.fat.loc[self.fat.celula == i, ["A", "B", "C"]].to_numpy())),
                {levels},
            )
        means = self.fat.groupby(["A", "B", "C"]).Delta_GPA.mean()
        for name in self.effects.index:
            contrast = sum(np.prod([level["ABC".index(f)] for f in name]) * value
                           for level, value in means.items()) / 4
            self.assertAlmostEqual(self.effects.loc[name, "efeito"], contrast)
        robust = ols("Delta_GPA ~ A*B*C", self.fat).fit(cov_type="HC3")
        p = anova_lm(robust, typ=3, robust="hc3")["PR(>F)"]
        expected = [p[name.replace("AB", "A:B").replace("AC", "A:C")
                      .replace("BC", "B:C") if len(name) < 3 else "A:B:C"]
                    for name in self.effects.index]
        np.testing.assert_allclose(self.effects.p_hc3, expected)
        np.testing.assert_allclose(self.effects.p_hc3_holm, multipletests(expected, method="holm")[1])
        self.assertLess(self.effects.loc["B", "p_hc3"], .05)
        self.assertGreater(self.effects.loc["B", "p_hc3_holm"], .05)

    def test_bootstrap_estratificado_reprodutivel(self):
        groups = {key: group.Delta_GPA.to_numpy()
                  for key, group in self.fat.groupby(["A", "B", "C"])}
        rng = np.random.default_rng(42)
        estimates = []
        for _ in range(5000):
            means = {key: values[rng.integers(0, len(values), len(values))].mean()
                     for key, values in groups.items()}
            estimates.append(sum(key[0] * mean for key, mean in means.items()) / 4)
        np.testing.assert_allclose(np.quantile(estimates, [.025, .975]),
                                   self.effects.loc["A", ["ic95_inf", "ic95_sup"]].to_numpy(dtype=float))

    def test_tabelas_da_apresentacao_refletem_os_dados(self):
        slide = ROOT / "apresentacao" / "entrega02_revisada"
        table = (slide / "tabela_celulas.tex").read_text(encoding="utf-8")
        for cell, row in pd.read_csv(DATA / "diagnostico_celulas.csv", index_col="celula").iterrows():
            lines = [line for line in table.splitlines()
                     if f"& {int(row['n'])} &" in line]
            self.assertEqual(len(lines), 1, f"célula {cell}")
            self.assertIn(f"{row['media']:.3f}".replace(".", ","), lines[0])
        effects_table = (slide / "tabela_efeitos.tex").read_text(encoding="utf-8")
        for name, row in self.effects.iterrows():
            lines = [line for line in effects_table.splitlines() if line.startswith(f"{name} &")]
            self.assertEqual(len(lines), 1)
            self.assertIn(f"{row.efeito:.4f}".replace(".", ","), lines[0])


if __name__ == "__main__":
    unittest.main()
