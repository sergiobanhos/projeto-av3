import os
import sys
# Garante que o diretório raiz do projeto esteja no path para evitar erros de importação local
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import time
import requests
import threading
from typing import List, Dict

# Componentes do Rich para criar uma CLI estonteante
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.layout import Layout
from rich.live import Live
from rich.text import Text
from rich.align import Align
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn

# Importamos a fila e o inicializador de threads do generator
from client.generator import log_queue, iniciar_simulacao_concorrente

console = Console()

# URL padrão da API (Nginx)
DEFAULT_URL = "http://localhost:8000"

def clear_terminal():
    os.system("cls" if os.name == "nt" else "clear")

def obter_url_unica(server_url: str) -> str:
    """Extrai a primeira URL caso seja passado uma lista separada por vírgulas."""
    return server_url.split(",")[0].strip() if "," in server_url else server_url

def get_cameras_from_api(server_url: str) -> List[dict]:
    """Obtém a lista de câmeras registradas no banco a partir da API."""
    try:
        url_unica = obter_url_unica(server_url)
        response = requests.get(f"{url_unica}/cameras", timeout=3)
        if response.status_code == 200:
            return response.json()
    except Exception:
        pass
    return []

def exibir_cabecalho(subtitulo: str = ""):
    """Renderiza um banner premium do sistema no topo."""
    header_text = Text("\n🚦 SMART CITY - MONITORAMENTO DE TRÂNSITO DISTRIBUÍDO 🚦", style="bold cyan")
    if subtitulo:
        header_text.append(f"\n{subtitulo}", style="italic white")
    
    panel = Panel(
        Align.center(header_text),
        style="on blue"
    )
    console.print(panel)

def menu_principal():
    server_url = DEFAULT_URL
    
    while True:
        clear_terminal()
        exibir_cabecalho("Sistemas Distribuídos - Faculdade")
        
        console.print(Panel(
            "[bold green]Menu de Operações:[/bold green]\n\n"
            "[bold cyan]1.[/bold cyan] 🚗 Iniciar Simulação Concorrente de Tráfego (Testar Carga e Distribuição)\n"
            "[bold cyan]2.[/bold cyan] 📷 Listar Câmeras Urbanas Ativas no Sistema\n"
            "[bold cyan]3.[/bold cyan] 🧾 Listar Infrações / Multas Registradas (Últimas 50)\n"
            "[bold cyan]4.[/bold cyan] 📊 Visualizar Estatísticas de Carga e Distribuição dos Servidores\n"
            "[bold cyan]5.[/bold cyan] ⚙️  Configurar URL do Servidor / Load Balancer\n"
            "[bold red]6. Sair[/bold red]",
            title="PAINEL CENTRAL DE OPERAÇÕES",
            style="bold white"
        ))
        
        console.print(f"\n[bold yellow]URL do Servidor Ativa:[/bold yellow] [bold white]{server_url}[/bold white]")
        opcao = console.input("\n[bold green]Selecione uma opção (1-6):[/bold green] ").strip()
        
        if opcao == "1":
            rodar_fluxo_simulacao(server_url)
        elif opcao == "2":
            listar_cameras(server_url)
        elif opcao == "3":
            listar_multas(server_url)
        elif opcao == "4":
            visualizar_estatisticas(server_url)
        elif opcao == "5":
            nova_url = console.input(f"Digite a nova URL do servidor (padrão {DEFAULT_URL}): ").strip()
            if nova_url:
                server_url = nova_url
                console.print(f"[green]URL atualizada com sucesso para: {server_url}[/green]")
            time.sleep(1.5)
        elif opcao == "6":
            console.print("[bold yellow]Saindo... Até logo![/bold yellow]")
            sys.exit(0)
        else:
            console.print("[bold red]Opção Inválida! Tente novamente.[/bold red]")
            time.sleep(1.5)

def listar_cameras(server_url: str):
    clear_terminal()
    exibir_cabecalho("Câmeras Cadastradas na Smart City")
    
    with console.status("[bold yellow]Carregando câmeras da API...[/bold yellow]") as status:
        cameras = get_cameras_from_api(server_url)
        
    if not cameras:
        console.print("[bold red]Não foi possível obter dados das câmeras. Verifique se as APIs e o Nginx estão online![/bold red]")
    else:
        table = Table(title="📷 CÂMERAS DE FISCALIZAÇÃO ATIVAS", show_lines=True)
        table.add_column("ID", style="dim", width=4)
        table.add_column("Código da Câmera", style="cyan")
        table.add_column("Localização Física", style="white")
        table.add_column("Limite de Velocidade", style="bold yellow", justify="right")
        
        for c in cameras:
            table.add_row(
                str(c["id"]),
                c["codigo"],
                c["localizacao"],
                f"{c['limite_velocidade']} km/h"
            )
            
        console.print(table)
        
    console.input("\nPressione [ENTER] para voltar ao menu...")

def listar_multas(server_url: str):
    clear_terminal()
    exibir_cabecalho("Últimas Multas de Trânsito Aplicadas")
    
    with console.status("[bold yellow]Carregando registros de multas...[/bold yellow]") as status:
        try:
            url_unica = obter_url_unica(server_url)
            response = requests.get(f"{url_unica}/multas?limit=30", timeout=3)
            multas = response.json() if response.status_code == 200 else []
        except Exception:
            multas = []
            
    if not multas:
        console.print("[bold red]Nenhuma multa localizada ou falha na conexão da API.[/bold red]")
    else:
        table = Table(title="🧾 REGISTROS DE INFRAÇÃO (FISCALIZAÇÃO ELETRÔNICA)", show_lines=True)
        table.add_column("ID", style="dim")
        table.add_column("Câmera", style="cyan")
        table.add_column("Placa", style="bold white")
        table.add_column("Infração", style="bold red")
        table.add_column("Gravidade", style="magenta")
        table.add_column("Valor", style="green", justify="right")
        table.add_column("Data/Hora", style="yellow")
        
        for m in multas:
            # Formata timestamp simples
            ts = m["timestamp"].split("T")[1][:8] if "T" in m["timestamp"] else m["timestamp"]
            table.add_row(
                str(m["id"]),
                m["camera_codigo"],
                m["placa"],
                m["tipo_infracao"].replace("_", " "),
                m["gravidade"],
                f"R$ {m['valor']:.2f}",
                ts
            )
            
        console.print(table)
        
    console.input("\nPressione [ENTER] para voltar ao menu...")

def visualizar_estatisticas(server_url: str):
    clear_terminal()
    exibir_cabecalho("Estatísticas de Carga e Distribuição de Rede")
    
    with console.status("[bold yellow]Obtendo métricas agregadas do cluster...[/bold yellow]") as status:
        try:
            url_unica = obter_url_unica(server_url)
            response = requests.get(f"{url_unica}/estatisticas", timeout=3)
            stats = response.json() if response.status_code == 200 else None
        except Exception:
            stats = None
            
    if not stats:
        console.print("[bold red]Falha ao obter as estatísticas de desempenho da API.[/bold red]")
    else:
        # Tabela Geral de Trânsito
        t_geral = Table(title="🚦 VOLUME E FLUXO", show_header=False)
        t_geral.add_row("Total de Passagens Processadas", f"[bold cyan]{stats['total_passagens']}[/bold cyan]")
        t_geral.add_row("Total de Infrações/Multas", f"[bold red]{stats['total_multas']}[/bold red]")
        t_geral.add_row("Tempo Médio de Inferência (Servidor)", f"[bold yellow]{stats['tempo_medio_processamento_ms']} ms[/bold yellow]")
        
        # Tabela de Distribuição de Multas
        t_multas = Table(title="🧾 INFRAÇÕES POR TIPO")
        t_multas.add_column("Tipo da Infração", style="cyan")
        t_multas.add_column("Quantidade", style="bold red", justify="right")
        for tipo, qtd in stats["distribuicao_multas"].items():
            t_multas.add_row(tipo.replace("_", " "), str(qtd))
            
        # Tabela de Carga por Réplica (Provando o Balanceamento)
        t_carga = Table(title="💻 DISTRIBUIÇÃO DE CARGA ENTRE AS APIS (NGINX)")
        t_carga.add_column("Réplica da API (Servidor)", style="cyan")
        t_carga.add_column("Requisições Atendidas", style="bold green", justify="right")
        t_carga.add_column("Proporção (%)", style="yellow", justify="right")
        
        total_p = stats["total_passagens"] or 1
        for inst, qtd in stats["distribuicao_carga_servidores"].items():
            pct = (qtd / total_p) * 100
            barra = "█" * int(pct / 10)
            t_carga.add_row(inst, str(qtd), f"{barra} {pct:.1f}%")
            
        console.print(Panel(t_geral, title="Métricas Gerais", style="white"))
        console.print(t_multas)
        console.print(t_carga)
        
    console.input("\nPressione [ENTER] para voltar ao menu...")

def rodar_fluxo_simulacao(server_url: str):
    clear_terminal()
    exibir_cabecalho("Configuração do Teste de Carga Concorrente")
    
    # 1. Carrega as câmeras cadastradas
    with console.status("[bold yellow]Verificando conexões e câmeras...[/bold yellow]") as status:
        cameras = get_cameras_from_api(server_url)
        
    if not cameras:
        console.print("[bold red]ERRO: Nenhuma câmera localizada na API pública. O servidor está ativo?[/bold red]")
        time.sleep(3)
        return

    console.print(f"[green]Conectado com sucesso![/green] Detectamos [bold cyan]{len(cameras)}[/bold cyan] câmeras cadastradas para simulação.")
    
    # 2. Configurações de carga
    try:
        total_passagens = int(console.input("\nDigite a quantidade de veículos por câmera (ex: 15): ").strip() or "15")
        delay = float(console.input("Digite o intervalo de tempo entre veículos em segundos (ex: 0.5): ").strip() or "0.5")
    except ValueError:
        console.print("[bold red]Valores inválidos. Retornando ao menu.[/bold red]")
        time.sleep(1.5)
        return

    # Limpa a fila antes de começar
    while not log_queue.empty():
        try:
            log_queue.get_nowait()
        except queue.Empty:
            break

    # Cria e inicia o progresso de execução
    stop_event = threading.Event()
    threads = iniciar_simulacao_concorrente(
        server_url=server_url,
        cameras=cameras,
        passagens_por_camera=total_passagens,
        delay=delay,
        stop_event=stop_event
    )

    console.print(f"\n[bold green]Simulação concorrente iniciada![/bold green] Rodando [bold white]{len(threads)}[/bold white] threads paralelas.")
    console.print("Preparando console de monitoramento dinâmico...")
    # 3. Renderização Dinâmica em Tempo Real
    # Marca o início exato do tráfego concorrente para o cálculo de throughput
    start_teste_time = time.time()

    total_esperado = len(cameras) * total_passagens
    processados = 0
    multas_contagem = 0
    falhas_contagem = 0
    tempo_rtt_total = 0
    tempo_ia_total = 0

    logs_recentes = []
    dist_replicas = {}

    # Define layout da tela
    layout = Layout()
    layout.split_column(
        Layout(name="superior", size=10),
        Layout(name="meio", size=15),
        Layout(name="inferior", size=10)
    )

    with Live(layout, refresh_per_second=5, screen=True) as live:
        while processados < total_esperado and not stop_event.is_set():
            # Processa itens da fila
            while not log_queue.empty():
                try:
                    item = log_queue.get_nowait()
                except queue.Empty:
                    break

                processados += 1
                res = item["resultado"]
                
                # Trata erros ou sucesso
                if not res.get("sucesso", False):
                    falhas_contagem += 1
                    logs_recentes.insert(0, f"[bold red]❌ FALHA:[/bold red] Câmera {item['camera_codigo']} -> {res.get('erro')}")
                else:
                    instancia = res["instancia_servidor"]
                    dist_replicas[instancia] = dist_replicas.get(instancia, 0) + 1
                    
                    tempo_rtt_total += res["rtt_cliente_ms"]
                    tempo_ia_total += res["tempo_computacional_ms"]

                    placa = res["veiculo"]["placa"]
                    modelo = res["veiculo"]["modelo"]
                    vel = res["veiculo"].get("placa", "N/A") # apenas para log
                    
                    multas = res["multas"]
                    
                    # Formata logs estilizados
                    if multas:
                        multas_contagem += len(multas)
                        for m in multas:
                            logs_recentes.insert(0, f"[bold red]⚡ INFRAÇÃO ({instancia}):[/bold red] Câmera {item['camera_codigo']} -> [bold white]{placa} ({modelo})[/bold white] MULTADO por {m['tipo_infracao']} ({m['descricao']})")
                    else:
                        logs_recentes.insert(0, f"[green]✔ OK ({instancia}):[/green] Câmera {item['camera_codigo']} -> [bold white]{placa} ({modelo})[/bold white] passou em conformidade.")

                # Mantém apenas os últimos 10 logs
                if len(logs_recentes) > 12:
                    logs_recentes.pop()

            # Renderiza Painel Superior (Geral e Progresso)
            pct_progresso = (processados / total_esperado) * 100
            p_bar = "█" * int(pct_progresso / 4) + "░" * (25 - int(pct_progresso / 4))
            
            inf_sup = Table.grid(expand=True)
            inf_sup.add_row(
                f"[bold cyan]Progresso Geral:[/bold cyan] {processados}/{total_esperado} ({pct_progresso:.1f}%) [{p_bar}]",
                f"[bold yellow]Multas Aplicadas:[/bold yellow] [bold red]{multas_contagem}[/bold red]"
            )
            inf_sup.add_row(
                f"[bold green]Conexões Efetuadas:[/bold green] {processados - falhas_contagem} com sucesso",
                f"[bold red]Falhas de Rede/Timeouts:[/bold red] {falhas_contagem}"
            )
            
            layout["superior"].update(Panel(
                inf_sup, 
                title="🚦 MONITORAMENTO GLOBAL DO CLUSTER", 
                style="cyan"
            ))

            # Renderiza Painel do Meio (Logs de trânsito em tempo real)
            log_text = Text()
            for log in logs_recentes:
                log_text.append(log + "\n")
            
            layout["meio"].update(Panel(
                log_text,
                title="🎥 FLUXO E INFRAÇÕES DE TRÂNSITO EM TEMPO REAL (EVENT LOG)",
                style="white"
            ))

            # Renderiza Painel Inferior (Carga do Nginx)
            t_carga = Table(expand=True, show_header=True)
            t_carga.add_column("Réplica do Servidor", style="cyan")
            t_carga.add_column("Carga Atendida", style="green", justify="right")
            t_carga.add_column("Percentual de Tráfego", style="yellow")

            total_validas = sum(dist_replicas.values()) or 1
            for inst in sorted(dist_replicas.keys()):
                qtd = dist_replicas[inst]
                p_replica = (qtd / total_validas) * 100
                b_replica = "█" * int(p_replica / 5)
                t_carga.add_row(inst, str(qtd), f"[{b_replica:<20}] {p_replica:.1f}%")

            layout["inferior"].update(Panel(
                t_carga,
                title="💻 BALANCEAMENTO DE CARGA (PROVANDO A ARQUITETURA DISTRIBUÍDA)",
                style="magenta"
            ))

            time.sleep(0.1)

    # Garante que as threads fechem se o loop encerrar mais cedo
    stop_event.set()
    for t in threads:
        t.join(timeout=1.0)

    # 4. Relatório Final de Performance (Consolidado de Computação Distribuída)
    clear_terminal()
    exibir_cabecalho("Relatório Final de Computação Distribuída e Performance")
    
    total_sucesso = processados - falhas_contagem
    rtt_medio = tempo_rtt_total / total_sucesso if total_sucesso > 0 else 0
    ia_media = tempo_ia_total / total_sucesso if total_sucesso > 0 else 0
    
    # Cálculos avançados para o artigo científico de Computação Distribuída
    duration_segundos = time.time() - start_teste_time
    throughput_req_seg = processados / duration_segundos if duration_segundos > 0 else 0
    tempo_rede_medio = max(0.0, rtt_medio - ia_media)

    t_resumo = Table(title="📊 MÉTRICAS CONSOLIDADAS DO TESTE DE CARGA", show_lines=True)
    t_resumo.add_column("Métrica de Performance", style="cyan")
    t_resumo.add_column("Resultado Obtido", justify="right")
    
    t_resumo.add_row("Total de Passagens Simuladas", str(processados))
    t_resumo.add_row("Requisições com Sucesso", f"[green]{total_sucesso}[/green]")
    t_resumo.add_row("Erros de Conexão/Timeouts", f"[red]{falhas_contagem}[/red]")
    t_resumo.add_row("Total de Multas Aplicadas", f"[bold red]{multas_contagem}[/bold red]")
    t_resumo.add_row("Tempo Médio Ida/Volta (RTT Cliente)", f"[bold yellow]{rtt_medio:.2f} ms[/bold yellow]")
    t_resumo.add_row("Tempo Médio de Inferência e Regras (Servidor)", f"[bold yellow]{ia_media:.2f} ms[/bold yellow]")
    t_resumo.add_row("Latência Estimada de Rede e Upload", f"[bold blue]{tempo_rede_medio:.2f} ms[/bold blue]")
    t_resumo.add_row("Duração Total do Teste de Carga", f"{duration_segundos:.2f} segundos")
    t_resumo.add_row("Vazão Real do Cluster (Throughput)", f"[bold green]{throughput_req_seg:.2f} reqs/seg[/bold green]")
    t_resumo.add_row("Taxa de Eficiência de Rede", f"[bold green]{(total_sucesso/processados)*100 if processados > 0 else 0:.1f}%[/bold green]")

    console.print(t_resumo)

    # Exibe a divisão final
    t_div = Table(title="💻 CARGA FINAL POR NÓ DA API (PROVA DO ROUND-ROBIN)")
    t_div.add_column("Servidor API", style="cyan")
    t_div.add_column("Requisições", justify="right", style="green")
    t_div.add_column("Percentual", justify="right", style="yellow")
    
    for inst, qtd in sorted(dist_replicas.items()):
        pct = (qtd / total_sucesso) * 100 if total_sucesso > 0 else 0
        t_div.add_row(inst, str(qtd), f"{pct:.1f}%")
    console.print(t_div)

    console.print("\n[bold green]Parabéns! O balanceador distribuiu a carga de trabalho de inferência com sucesso![/bold green]")
    console.input("\nPressione [ENTER] para voltar ao menu principal...")

if __name__ == "__main__":
    menu_principal()
