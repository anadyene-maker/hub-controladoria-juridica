import flet as ft
from datetime import datetime
from database import DB_PATH, get_connection, init_db, obter_kpis_controladoria
from seed_demo import popular_dados_demo


def main(page: ft.Page):
    page.title = "Hub de Controladoria Jurídica | Legal Ops"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#F4F6F9"
    page.padding = 24
    page.window_width = 1200
    page.window_height = 800

    # Inicializa banco e garante dados de demonstração se estiver vazio
    init_db()
    if obter_kpis_controladoria()["processos_ativos"] == 0:
        popular_dados_demo()

    # Controles de filtro
    filtro_status = ft.Dropdown(
        label="Status do Prazo",
        width=200,
        value="Em Aberto",
        options=[
            ft.dropdown.Option("Em Aberto"),
            ft.dropdown.Option("Todos"),
            ft.dropdown.Option("Pendente"),
            ft.dropdown.Option("Em Elaboração"),
            ft.dropdown.Option("Em Revisão"),
            ft.dropdown.Option("Protocolado"),
        ],
    )

    filtro_area = ft.Dropdown(
        label="Área do Direito",
        width=180,
        value="Todas",
        options=[
            ft.dropdown.Option("Todas"),
            ft.dropdown.Option("Empresarial"),
            ft.dropdown.Option("Tributário"),
            ft.dropdown.Option("Trabalhista"),
            ft.dropdown.Option("Cível"),
        ],
    )

    campo_busca = ft.TextField(
        label="Buscar por CNJ, Cliente ou Ato",
        width=280,
        prefix_icon=ft.Icons.SEARCH,
    )

    row_kpis = ft.Row(spacing=16, wrap=True)
    tabela_prazos = ft.DataTable(
        bgcolor=ft.Colors.WHITE,
        border=ft.border.all(1, "#E2E8F0"),
        border_radius=8,
        vertical_lines=ft.BorderSide(1, "#F1F5F9"),
        horizontal_lines=ft.BorderSide(1, "#E2E8F0"),
        heading_row_color="#1E293B",
        heading_text_style=ft.TextStyle(color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
        columns=[
            ft.DataColumn(ft.Text("Vencimento")),
            ft.DataColumn(ft.Text("Prioridade")),
            ft.DataColumn(ft.Text("Processo (CNJ)")),
            ft.DataColumn(ft.Text("Cliente / Área")),
            ft.DataColumn(ft.Text("Ato Processual")),
            ft.DataColumn(ft.Text("Responsável")),
            ft.DataColumn(ft.Text("Status")),
            ft.DataColumn(ft.Text("Ação")),
        ],
        rows=[],
    )

    lista_auditoria = ft.Column(spacing=8)

    def cor_prioridade(prioridade: str) -> str:
        mapa = {
            "Crítica": "#DC2626",
            "Alta": "#EA580C",
            "Média": "#2563EB",
            "Baixa": "#16A34A",
        }
        return mapa.get(prioridade, "#475569")

    def cor_auditoria(status: str) -> str:
        mapa = {
            "Conforme": "#16A34A",
            "Alerta de SLA": "#EA580C",
            "Pendência Documental": "#D97706",
            "Retrabalho Identificado": "#DC2626",
        }
        return mapa.get(status, "#475569")

    def criar_card_kpi(titulo: str, valor: str, subtitulo: str, cor_borda: str, icone) -> ft.Container:
        return ft.Container(
            width=220,
            padding=16,
            bgcolor=ft.Colors.WHITE,
            border_radius=10,
            border=ft.border.only(left=ft.BorderSide(5, cor_borda)),
            shadow=ft.BoxShadow(blur_radius=6, color="#14000000", offset=ft.Offset(0, 2)),
            content=ft.Column(
                spacing=6,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(titulo, size=12, color="#64748B", weight=ft.FontWeight.W_600),
                            ft.Icon(icone, color=cor_borda, size=20),
                        ],
                    ),
                    ft.Text(valor, size=22, weight=ft.FontWeight.BOLD, color="#0F172A"),
                    ft.Text(subtitulo, size=11, color="#94A3B8"),
                ],
            ),
        )

    def marcar_protocolado(prazo_id: int, processo_id: int):
        agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        protocolo_ficticio = f"PROT-{datetime.now().strftime('%Y%m%d')}-{prazo_id:03d}"
        with get_connection() as conn:
            conn.execute(
                """
                UPDATE prazos_fatais
                SET status_prazo = 'Protocolado',
                    protocolo_numero = ?,
                    concluido_em = ?
                WHERE id = ?;
                """,
                (protocolo_ficticio, agora, prazo_id),
            )
            conn.execute(
                """
                INSERT INTO status_controladoria (
                    processo_id, prazo_id, etapa_fluxo, status_auditoria,
                    analista_controladoria, detalhe_ocorrencia
                ) VALUES (?, ?, 'Baixa e Arquivamento', 'Conforme', 'Ana Pires', ?);
                """,
                (
                    processo_id,
                    prazo_id,
                    f"Protocolo conferido e baixado no painel ({protocolo_ficticio}).",
                ),
            )
            conn.commit()

        page.snack_bar = ft.SnackBar(
            content=ft.Text(f"Prazo baixado com sucesso! Comprovante: {protocolo_ficticio}"),
            bgcolor="#16A34A",
        )
        page.snack_bar.open = True
        atualizar_tela()

    def carregar_kpis():
        kpis = obter_kpis_controladoria()
        valor_formatado = f"R$ {kpis['valor_carteira_ativa']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        row_kpis.controls = [
            criar_card_kpi(
                "PROCESSOS ATIVOS",
                str(kpis["processos_ativos"]),
                "Carteira em acompanhamento",
                "#1E3A8A",
                ft.Icons.FOLDER_SHARED,
            ),
            criar_card_kpi(
                "PRAZOS EM ABERTO",
                str(kpis["prazos_abertos"]),
                "Aguardando protocolo",
                "#2563EB",
                ft.Icons.EVENT_NOTE,
            ),
            criar_card_kpi(
                "ALTA / CRÍTICA",
                str(kpis["prazos_alta_criticidade"]),
                "Prioridade máxima SLA",
                "#DC2626",
                ft.Icons.WARNING_AMBER_ROUNDED,
            ),
            criar_card_kpi(
                "ALERTAS AUDITORIA",
                str(kpis["alertas_auditoria"]),
                "Pendências documentais/SLA",
                "#EA580C",
                ft.Icons.FACT_CHECK,
            ),
            criar_card_kpi(
                "VALOR DA CARTEIRA",
                valor_formatado,
                "Soma das causas ativas",
                "#0D9488",
                ft.Icons.ACCOUNT_BALANCE,
            ),
        ]

    def carregar_tabela():
        query = """
            SELECT
                pf.id AS prazo_id,
                p.id AS processo_id,
                p.numero_cnj,
                p.cliente,
                p.area_direito,
                pf.tipo_ato,
                pf.data_limite,
                pf.prioridade,
                pf.status_prazo,
                pf.responsavel_execucao,
                pf.protocolo_numero
            FROM prazos_fatais pf
            INNER JOIN processos p ON p.id = pf.processo_id
            WHERE 1=1
        """
        params = []

        if filtro_status.value == "Em Aberto":
            query += " AND pf.status_prazo NOT IN ('Protocolado', 'Cumprido')"
        elif filtro_status.value != "Todos":
            query += " AND pf.status_prazo = ?"
            params.append(filtro_status.value)

        if filtro_area.value != "Todas":
            query += " AND p.area_direito = ?"
            params.append(filtro_area.value)

        if campo_busca.value and campo_busca.value.strip():
            termo = f"%{campo_busca.value.strip()}%"
            query += " AND (p.numero_cnj LIKE ? OR p.cliente LIKE ? OR pf.tipo_ato LIKE ?)"
            params.extend([termo, termo, termo])

        query += " ORDER BY pf.data_limite ASC;"

        with get_connection() as conn:
            rows = conn.execute(query, params).fetchall()

        novas_linhas = []
        for r in rows:
            data_br = datetime.strptime(r["data_limite"], "%Y-%m-%d").strftime("%d/%m/%Y")
            badge_prioridade = ft.Container(
                padding=ft.padding.symmetric(horizontal=8, vertical=4),
                border_radius=6,
                bgcolor=cor_prioridade(r["prioridade"]),
                content=ft.Text(r["prioridade"], color=ft.Colors.WHITE, size=11, weight=ft.FontWeight.BOLD),
            )

            if r["status_prazo"] not in ("Protocolado", "Cumprido"):
                botao_acao = ft.ElevatedButton(
                    "Baixar Prazo",
                    icon=ft.Icons.CHECK_CIRCLE_OUTLINE,
                    bgcolor="#0F172A",
                    color=ft.Colors.WHITE,
                    on_click=lambda e, pid=r["prazo_id"], proc_id=r["processo_id"]: marcar_protocolado(pid, proc_id),
                )
            else:
                botao_acao = ft.Text(
                    r["protocolo_numero"] or "Concluído",
                    size=11,
                    color="#16A34A",
                    weight=ft.FontWeight.BOLD,
                )

            novas_linhas.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(data_br, weight=ft.FontWeight.BOLD)),
                        ft.DataCell(badge_prioridade),
                        ft.DataCell(ft.Text(r["numero_cnj"], size=12)),
                        ft.DataCell(
                            ft.Column(
                                spacing=2,
                                alignment=ft.MainAxisAlignment.CENTER,
                                controls=[
                                    ft.Text(r["cliente"], size=12, weight=ft.FontWeight.W_600),
                                    ft.Text(r["area_direito"], size=11, color="#64748B"),
                                ],
                            )
                        ),
                        ft.DataCell(ft.Text(r["tipo_ato"], size=12)),
                        ft.DataCell(ft.Text(r["responsavel_execucao"], size=12)),
                        ft.DataCell(ft.Text(r["status_prazo"], size=12)),
                        ft.DataCell(botao_acao),
                    ]
                )
            )
        tabela_prazos.rows = novas_linhas

    def carregar_auditoria():
        with get_connection() as conn:
            rows = conn.execute(
                """
                SELECT
                    sc.etapa_fluxo,
                    sc.status_auditoria,
                    sc.analista_controladoria,
                    sc.detalhe_ocorrencia,
                    sc.registrado_em,
                    p.numero_cnj
                FROM status_controladoria sc
                INNER JOIN processos p ON p.id = sc.processo_id
                ORDER BY sc.id DESC
                LIMIT 6;
                """
            ).fetchall()

        cards = []
        for r in rows:
            cor = cor_auditoria(r["status_auditoria"])
            cards.append(
                ft.Container(
                    padding=12,
                    bgcolor=ft.Colors.WHITE,
                    border_radius=8,
                    border=ft.border.all(1, "#E2E8F0"),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                spacing=3,
                                expand=True,
                                controls=[
                                    ft.Text(
                                        f"{r['etapa_fluxo']}  •  CNJ: {r['numero_cnj']}",
                                        weight=ft.FontWeight.BOLD,
                                        size=12,
                                        color="#1E293B",
                                    ),
                                    ft.Text(r["detalhe_ocorrencia"] or "", size=12, color="#475569"),
                                ],
                            ),
                            ft.Container(
                                padding=ft.padding.symmetric(horizontal=10, vertical=4),
                                border_radius=6,
                                bgcolor=cor,
                                content=ft.Text(
                                    r["status_auditoria"],
                                    color=ft.Colors.WHITE,
                                    size=11,
                                    weight=ft.FontWeight.BOLD,
                                ),
                            ),
                        ],
                    ),
                )
            )
        lista_auditoria.controls = cards

    def atualizar_tela(e=None):
        carregar_kpis()
        carregar_tabela()
        carregar_auditoria()
        page.update()

    def resetar_demo(e):
        popular_dados_demo(resetar=True)
        page.snack_bar = ft.SnackBar(
            content=ft.Text("Base de demonstração restaurada com sucesso!"),
            bgcolor="#2563EB",
        )
        page.snack_bar.open = True
        atualizar_tela()

    filtro_status.on_change = atualizar_tela
    filtro_area.on_change = atualizar_tela
    campo_busca.on_change = atualizar_tela

    header = ft.Row(
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        controls=[
            ft.Column(
                spacing=2,
                controls=[
                    ft.Text("Hub de Controladoria Jurídica", size=24, weight=ft.FontWeight.BOLD, color="#0F172A"),
                    ft.Text(
                        "Gestão de Prazos Fatais, Auditoria de Fluxo e Indicadores (Legal Ops)",
                        size=13,
                        color="#64748B",
                    ),
                ],
            ),
            ft.OutlinedButton(
                "Resetar Dados Demo",
                icon=ft.Icons.REFRESH,
                on_click=resetar_demo,
            ),
        ],
    )

    barra_filtros = ft.Row(
        spacing=12,
        wrap=True,
        controls=[campo_busca, filtro_status, filtro_area],
    )

    page.add(
        ft.Column(
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            spacing=20,
            controls=[
                header,
                row_kpis,
                ft.Divider(height=1, color="#CBD5E1"),
                ft.Text("Fila de Prazos Fatais e Compromissos", size=16, weight=ft.FontWeight.BOLD, color="#1E293B"),
                barra_filtros,
                ft.Row(controls=[tabela_prazos], scroll=ft.ScrollMode.AUTO),
                ft.Divider(height=1, color="#CBD5E1"),
                ft.Text("Trilha de Auditoria & Qualidade (Controladoria)", size=16, weight=ft.FontWeight.BOLD, color="#1E293B"),
                lista_auditoria,
            ],
        )
    )

    atualizar_tela()


if __name__ == "__main__":
    ft.app(target=main)
