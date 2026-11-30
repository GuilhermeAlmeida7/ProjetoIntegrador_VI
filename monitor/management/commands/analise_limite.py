"""Análise de limite pela ótica do orçamento de revisão.

Mostra, para algumas frações do volume que a equipe conseguiria revisar,
quantas fraudes a política `OrcamentoDeRevisao` pegaria na demonstração. É a
versão em aplicação da análise de limite feita no notebook.

    python manage.py analise_limite --fracoes 0.005 0.01 0.02
"""

from django.core.management.base import BaseCommand

from ml import pontuar as pt
from ml.politica import OrcamentoDeRevisao


class Command(BaseCommand):
    help = "Fraudes pegas por fração revisada, usando a política de orçamento de revisão."

    def add_arguments(self, parser):
        parser.add_argument(
            "--fracoes",
            nargs="+",
            type=float,
            default=[0.005, 0.01, 0.02, 0.05],
            help="Frações do volume a revisar (ex.: 0.01 = 1%%).",
        )

    def handle(self, *args, **opcoes):
        demo = pt.carregar_demo()
        total_fraudes = int(demo["Class"].sum())
        self.stdout.write(f"Demo: {len(demo)} transações, {total_fraudes} fraudes.\n")
        self.stdout.write(f"{'fração':>8} {'revisadas':>10} {'fraudes':>8} {'precisão':>9}")
        for fracao in sorted(opcoes["fracoes"]):
            resultado = pt.pontuar_transacoes(demo, politica=OrcamentoDeRevisao(fracao))
            revisadas = int(resultado["suspeita"].sum())
            pegas = int((resultado["suspeita"] & (demo["Class"] == 1)).sum())
            precisao = pegas / revisadas if revisadas else 0.0
            self.stdout.write(f"{fracao:>8.1%} {revisadas:>10} {pegas:>8} {precisao:>9.1%}")
