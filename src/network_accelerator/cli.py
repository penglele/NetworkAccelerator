"""
Command-line interface for network accelerator
"""

import asyncio
import logging
import sys
from typing import Optional
import click
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from rich.text import Text

from .core.accelerator import NetworkAccelerator
from .config.settings import AcceleratorConfig, load_config, save_config, create_default_config


console = Console()


def setup_logging(log_level: str) -> None:
    """Setup logging configuration"""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


@click.group()
@click.option('--config', '-c', help='Configuration file path')
@click.option('--log-level', default='INFO', help='Logging level')
@click.pass_context
def cli(ctx, config: Optional[str], log_level: str):
    """Network Accelerator - High-performance network optimization tool"""
    ctx.ensure_object(dict)
    ctx.obj['config_path'] = config
    ctx.obj['log_level'] = log_level
    
    setup_logging(log_level)


@cli.command()
@click.option('--url', '-u', required=True, help='Target URL')
@click.option('--method', '-m', default='GET', help='HTTP method')
@click.option('--data', '-d', help='Request data')
@click.option('--headers', '-H', multiple=True, help='Request headers (key:value)')
@click.option('--timeout', '-t', type=float, help='Request timeout')
@click.option('--iterations', '-i', default=1, help='Number of iterations')
@click.pass_context
def request(ctx, url: str, method: str, data: Optional[str], headers: tuple, timeout: Optional[float], iterations: int):
    """Execute accelerated network request"""
    config = load_config(ctx.obj['config_path'])
    
    # Parse headers
    header_dict = {}
    for header in headers:
        if ':' in header:
            key, value = header.split(':', 1)
            header_dict[key.strip()] = value.strip()
    
    async def run_request():
        async with NetworkAccelerator(config) as accelerator:
            console.print(f"[bold blue]Executing {iterations} request(s) to {url}[/bold blue]")
            
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console
            ) as progress:
                task = progress.add_task("Processing requests...", total=iterations)
                
                for i in range(iterations):
                    try:
                        start_time = asyncio.get_event_loop().time()
                        
                        response = await accelerator.accelerate_request(
                            method=method,
                            url=url,
                            headers=header_dict,
                            data=data.encode() if data else None,
                            timeout=timeout
                        )
                        
                        end_time = asyncio.get_event_loop().time()
                        response_time = end_time - start_time
                        
                        # Display results
                        table = Table(title=f"Request {i+1} Results")
                        table.add_column("Property", style="cyan")
                        table.add_column("Value", style="green")
                        
                        table.add_row("Status", str(response.get('status', 'N/A')))
                        table.add_row("Response Time", f"{response_time:.3f}s")
                        table.add_row("Data Size", f"{len(response.get('data', b''))} bytes")
                        table.add_row("URL", response.get('url', 'N/A'))
                        
                        console.print(table)
                        
                        if response.get('data'):
                            console.print(f"[dim]Response preview: {response['data'][:100]}...[/dim]")
                        
                    except Exception as e:
                        console.print(f"[red]Request {i+1} failed: {e}[/red]")
                    
                    progress.update(task, advance=1)
                
                # Display final statistics
                stats = await accelerator.get_stats()
                metrics = await accelerator.get_performance_metrics()
                
                console.print("\n[bold]Final Statistics:[/bold]")
                stats_table = Table()
                stats_table.add_column("Metric", style="cyan")
                stats_table.add_column("Value", style="green")
                
                stats_table.add_row("Total Requests", str(stats.total_requests))
                stats_table.add_row("Successful Requests", str(stats.successful_requests))
                stats_table.add_row("Failed Requests", str(stats.failed_requests))
                stats_table.add_row("Average Response Time", f"{stats.average_response_time:.3f}s")
                stats_table.add_row("Active Connections", str(stats.active_connections))
                
                console.print(stats_table)
    
    asyncio.run(run_request())


@cli.command()
@click.pass_context
def status(ctx):
    """Show accelerator status and statistics"""
    config = load_config(ctx.obj['config_path'])
    
    async def show_status():
        async with NetworkAccelerator(config) as accelerator:
            console.print("[bold blue]Network Accelerator Status[/bold blue]")
            
            # Configuration
            config_table = Table(title="Configuration")
            config_table.add_column("Setting", style="cyan")
            config_table.add_column("Value", style="green")
            
            config_table.add_row("Max Connections", str(config.max_connections))
            config_table.add_row("Connection Timeout", f"{config.connection_timeout}s")
            config_table.add_row("Routing Strategy", config.routing_strategy.value)
            config_table.add_row("Compression", "Enabled" if config.enable_compression else "Disabled")
            config_table.add_row("Encryption", "Enabled" if config.enable_encryption else "Disabled")
            config_table.add_row("Prometheus", "Enabled" if config.enable_prometheus else "Disabled")
            
            console.print(config_table)
            
            # Performance metrics
            metrics = await accelerator.get_performance_metrics()
            
            perf_table = Table(title="Performance Metrics")
            perf_table.add_column("Metric", style="cyan")
            perf_table.add_column("Value", style="green")
            
            system_metrics = metrics['monitor_metrics']['system']
            perf_table.add_row("CPU Usage", f"{system_metrics.cpu_percent:.1f}%")
            perf_table.add_row("Memory Usage", f"{system_metrics.memory_percent:.1f}%")
            perf_table.add_row("Network Sent", f"{system_metrics.network_bytes_sent:,} bytes")
            perf_table.add_row("Network Received", f"{system_metrics.network_bytes_recv:,} bytes")
            
            console.print(perf_table)
            
            # Alerts
            alerts = await accelerator.monitor.get_alerts()
            if alerts:
                alert_table = Table(title="Active Alerts")
                alert_table.add_column("Type", style="cyan")
                alert_table.add_column("Severity", style="red")
                alert_table.add_column("Message", style="yellow")
                
                for alert in alerts:
                    alert_table.add_row(
                        alert['type'],
                        alert['severity'],
                        alert['message']
                    )
                
                console.print(alert_table)
            else:
                console.print("[green]No active alerts[/green]")
    
    asyncio.run(show_status())


@cli.command()
@click.option('--output', '-o', help='Output file path')
@click.pass_context
def metrics(ctx, output: Optional[str]):
    """Export performance metrics"""
    config = load_config(ctx.obj['config_path'])
    
    async def export_metrics():
        async with NetworkAccelerator(config) as accelerator:
            metrics = await accelerator.get_performance_metrics()
            
            if output:
                import json
                with open(output, 'w') as f:
                    json.dump(metrics, f, indent=2, default=str)
                console.print(f"[green]Metrics exported to {output}[/green]")
            else:
                console.print(Panel(
                    Text(str(metrics), style="monospace"),
                    title="Performance Metrics",
                    border_style="blue"
                ))
    
    asyncio.run(export_metrics())


@cli.command()
def init():
    """Initialize default configuration"""
    create_default_config()
    console.print("[green]Default configuration created successfully![/green]")


@cli.command()
@click.option('--config', '-c', help='Configuration file path')
def validate(config: Optional[str]):
    """Validate configuration"""
    try:
        config_obj = load_config(config)
        config_obj.validate()
        console.print("[green]Configuration is valid![/green]")
    except Exception as e:
        console.print(f"[red]Configuration validation failed: {e}[/red]")
        sys.exit(1)


def main():
    """Main entry point"""
    cli()


if __name__ == '__main__':
    main()
