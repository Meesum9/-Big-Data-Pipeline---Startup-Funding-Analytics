#!/usr/bin/env python3
"""
Big Data Pipeline - Main Entry Point
Startup Funding Data Processing and Analytics
"""

import argparse
import sys
import os
from pathlib import Path

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.etl_pipeline import etl_pipeline
from src.database import db_manager
from src.config import Config

def main():
    """Main entry point for the Big Data Pipeline"""
    
    parser = argparse.ArgumentParser(
        description='Big Data Pipeline - Startup Funding Analytics',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py init                          # Initialize database
  python main.py etl --source kaggle --dataset "justinas/startup-investments"
  python main.py etl --source csv --file "data/raw/startup_data.csv"
  python main.py status                        # Show pipeline status
  python main.py dashboard                     # Start Streamlit dashboard
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Initialize database command
    init_parser = subparsers.add_parser('init', help='Initialize database with schema')
    init_parser.add_argument('--force', action='store_true', help='Force re-initialization')
    
    # ETL command
    etl_parser = subparsers.add_parser('etl', help='Run ETL pipeline')
    etl_group = etl_parser.add_mutually_exclusive_group(required=True)
    etl_group.add_argument('--kaggle', dest='source', action='store_const', const='kaggle',
                          help='Extract from Kaggle dataset')
    etl_group.add_argument('--csv', dest='source', action='store_const', const='csv',
                          help='Extract from CSV file')
    
    etl_parser.add_argument('--dataset', help='Kaggle dataset name (e.g., "justinas/startup-investments")')
    etl_parser.add_argument('--file', help='CSV file path')
    etl_parser.add_argument('--dry-run', action='store_true', help='Run ETL without loading to database')
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Show pipeline and database status')
    
    # Dashboard command
    dashboard_parser = subparsers.add_parser('dashboard', help='Start Streamlit dashboard')
    dashboard_parser.add_argument('--port', type=int, default=8501, help='Port for dashboard')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    try:
        if args.command == 'init':
            initialize_database(args.force)
        elif args.command == 'etl':
            run_etl(args)
        elif args.command == 'status':
            show_status()
        elif args.command == 'dashboard':
            start_dashboard(args.port)
        else:
            parser.print_help()
            
    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

def initialize_database(force=False):
    """Initialize database with schema"""
    print("🗄️  Initializing database...")
    
    if force:
        print("⚠️  Force re-initialization requested")
        response = input("This will drop all existing tables. Are you sure? (y/N): ")
        if response.lower() != 'y':
            print("Operation cancelled")
            return
    
    try:
        # Initialize database schema
        sql_file = os.path.join(os.path.dirname(__file__), 'sql', 'init_db.sql')
        db_manager.initialize_database(sql_file)
        
        print("✅ Database initialized successfully")
        
        # Show table information
        print("\n📊 Database Tables:")
        tables = ['startups', 'funding_rounds', 'industries', 'investors']
        for table in tables:
            if db_manager.table_exists(table):
                info = db_manager.get_table_info(table)
                print(f"  📋 {table}: {info.get('row_count', 0)} rows")
        
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        raise

def run_etl(args):
    """Run ETL pipeline"""
    print("🚀 Starting ETL Pipeline...")
    
    # Validate arguments
    if args.source == 'kaggle' and not args.dataset:
        print("❌ Kaggle dataset name required when using --kaggle")
        return
    
    if args.source == 'csv' and not args.file:
        print("❌ CSV file path required when using --csv")
        return
    
    try:
        # Run ETL pipeline
        if args.source == 'kaggle':
            success = etl_pipeline.run_pipeline('kaggle', args.dataset)
        else:
            success = etl_pipeline.run_pipeline('csv', args.file)
        
        if success:
            print("✅ ETL Pipeline completed successfully")
            
            if not args.dry_run:
                # Show summary statistics
                show_status()
        else:
            print("❌ ETL Pipeline failed")
            
    except Exception as e:
        print(f"❌ ETL Pipeline error: {e}")
        raise

def show_status():
    """Show pipeline and database status"""
    print("📊 Pipeline Status")
    print("=" * 50)
    
    try:
        status = etl_pipeline.get_pipeline_status()
        
        if status.get('database_connected'):
            print("✅ Database Connected")
            
            tables = status.get('tables', {})
            print(f"\n📋 Database Tables:")
            
            for table_name, table_info in tables.items():
                if table_info and 'row_count' in table_info:
                    count = table_info['row_count']
                    print(f"  📊 {table_name}: {count:,} rows")
                else:
                    print(f"  ❓ {table_name}: Not found")
        else:
            print("❌ Database Not Connected")
            if 'error' in status:
                print(f"   Error: {status['error']}")
        
        print(f"\n📅 Last Updated: {status.get('last_updated', 'Unknown')}")
        
    except Exception as e:
        print(f"❌ Error getting status: {e}")

def start_dashboard(port):
    """Start Streamlit dashboard"""
    print(f"🚀 Starting Streamlit Dashboard on port {port}...")
    
    try:
        import subprocess
        import sys
        
        # Get the path to streamlit app
        app_path = os.path.join(os.path.dirname(__file__), 'streamlit', 'app.py')
        
        # Start streamlit
        subprocess.run([
            sys.executable, '-m', 'streamlit', 'run', app_path,
            '--server.port', str(port),
            '--server.address', 'localhost',
            '--browser.gatherUsageStats', 'false'
        ])
        
    except Exception as e:
        print(f"❌ Error starting dashboard: {e}")
        raise

if __name__ == "__main__":
    main()
