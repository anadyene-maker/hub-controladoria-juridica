from datetime import date, timedelta
from pathlib import Path
from database import DB_PATH, get_connection, init_db, listar_prazos_criticos, obter_kpis_controladoria


def popular_dados_demo(db_path: Path = DB_PATH, resetar: bool = True) -> None:
    """Popula o banco com processos, prazos fatais e registros de controladoria fictícios."""
    init_db(db_path)

    hoje = date.today()

    def data_relativa(dias: int) -> str:
        return (hoje + timedelta(days=dias)).isoformat()

    with get_connection(db_path) as conn:
        cursor = conn.cursor()

        if resetar:
            cursor.execute("DELETE FROM status_controladoria;")
            cursor.execute("DELETE FROM prazos_fatais;")
            cursor.execute("DELETE FROM processos;")
            cursor.execute("DELETE FROM sqlite_sequence WHERE name IN ('processos', 'prazos_fatais', 'status_controladoria');")

        # 1. Processos fictícios com padrão real de CNJ e varas de MS/TRF3
        processos_demo = [
            (
                "0814522-19.2025.8.12.0001",
                "Distribuidora Pantanal Alimentos Ltda.",
                "Transportadora Rota Sul S.A.",
                "Empresarial",
                "TJMS - Campo Grande",
                "4ª Vara Cível",
                148500.00,
                "Dr. Henrique Vasconcelos",
                "Ativo",
                "Possível",
                "Contrato de fornecimento com cláusula penal em discussão; documentos fiscais conferidos.",
            ),
            (
                "5003910-44.2025.4.03.6000",
                "Metalúrgica Cerrado Industrial Ltda.",
                "União Federal (Fazenda Nacional)",
                "Tributário",
                "TRF3 - 1ª Subseção Campo Grande",
                "2ª Vara Federal",
                420000.00,
                "Dra. Camila Nogueira",
                "Ativo",
                "Provável",
                "Ação anulatória de débito fiscal (ICMS na base do PIS/COFINS); guias DARF auditadas.",
            ),
            (
                "0024891-77.2025.5.24.0003",
                "Agropecuária Vale Verde S.A.",
                "Marcos Vinícius Ferreira",
                "Trabalhista",
                "TRT24 - Campo Grande",
                "3ª Vara do Trabalho",
                67300.00,
                "Dr. Rafael Mendonça",
                "Acordo em Andamento",
                "Possível",
                "Contestação e cartões de ponto anexados; aguardando homologação de minuta de acordo.",
            ),
            (
                "0831104-88.2024.8.12.0001",
                "Construtora Horizonte MS Ltda.",
                "Condomínio Residencial Ipê Roxo",
                "Cível",
                "TJMS - Campo Grande",
                "11ª Vara Cível",
                215000.00,
                "Dra. Camila Nogueira",
                "Ativo",
                "Remoto",
                "Perícia de engenharia concluída; laudo técnico favorável à defesa.",
            ),
            (
                "0809876-12.2026.8.12.0002",
                "Clínica Médica Santa Clara Ltda.",
                "Operadora Saúde Centro-Oeste",
                "Empresarial",
                "TJMS - Dourados",
                "2ª Vara Cível",
                94200.00,
                "Dr. Henrique Vasconcelos",
                "Ativo",
                "Possível",
                "Cobrança de glosas hospitalares; planilha de faturamento validada pela controladoria.",
            ),
            (
                "5001120-09.2024.4.03.6000",
                "Supermercados Boa Safra Ltda.",
                "União Federal (Fazenda Nacional)",
                "Tributário",
                "TRF3 - 1ª Subseção Campo Grande",
                "1ª Vara Federal",
                310800.00,
                "Dr. Rafael Mendonça",
                "Suspenso",
                "Possível",
                "Processo sobrestado aguardando julgamento de tema repetitivo no STJ.",
            ),
        ]

        cursor.executemany(
            """
            INSERT INTO processos (
                numero_cnj, cliente, parte_contraria, area_direito,
                tribunal_comarca, vara_orgao, valor_causa, advogado_responsavel,
                status_processo, risco_contingencia, observacoes_auditoria
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
            """,
            processos_demo,
        )

        # 2. Prazos Fatais vinculados aos processos (usando datas relativas a hoje)
        prazos_demo = [
            (
                1,
                "Contestação com Reconvenção",
                data_relativa(-10),
                data_relativa(-9),
                data_relativa(2),
                15,
                "Dr. Henrique Vasconcelos",
                "Crítica",
                "Em Revisão",
                None,
                None,
            ),
            (
                2,
                "Réplica à Contestação e Juntada de Planilha",
                data_relativa(-8),
                data_relativa(-7),
                data_relativa(4),
                15,
                "Dra. Camila Nogueira",
                "Alta",
                "Em Elaboração",
                None,
                None,
            ),
            (
                3,
                "Manifestação sobre Proposta de Acordo",
                data_relativa(-4),
                data_relativa(-3),
                data_relativa(1),
                5,
                "Dr. Rafael Mendonça",
                "Crítica",
                "Pendente",
                None,
                None,
            ),
            (
                4,
                "Alegações Finais por Memoriais",
                data_relativa(-12),
                data_relativa(-11),
                data_relativa(6),
                15,
                "Dra. Camila Nogueira",
                "Média",
                "Em Elaboração",
                None,
                None,
            ),
            (
                5,
                "Especificação de Provas e Quesitos",
                data_relativa(-3),
                data_relativa(-2),
                data_relativa(8),
                10,
                "Dr. Henrique Vasconcelos",
                "Média",
                "Pendente",
                None,
                None,
            ),
            (
                1,
                "Comprovação de Custas Iniciais Complementares",
                data_relativa(-15),
                data_relativa(-14),
                data_relativa(-2),
                5,
                "Ana Pires (Controladoria)",
                "Baixa",
                "Protocolado",
                "TJMS-2026.998412-0",
                data_relativa(-3),
            ),
        ]

        cursor.executemany(
            """
            INSERT INTO prazos_fatais (
                processo_id, tipo_ato, data_disponibilizacao, data_publicacao,
                data_limite, dias_uteis, responsavel_execucao, prioridade,
                status_prazo, protocolo_numero, concluido_em
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
            """,
            prazos_demo,
        )

        # 3. Registros de Auditoria / Controladoria Jurídica
        auditorias_demo = [
            (
                1,
                1,
                "Revisão Pré-Protocolo",
                "Alerta de SLA",
                "Ana Pires",
                "Prazo fatal vence em 48h; peça em revisão final aguardando assinatura digital.",
            ),
            (
                2,
                2,
                "Conferência Documental",
                "Pendência Documental",
                "Ana
