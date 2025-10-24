#!/usr/bin/env python3
"""Enhanced CLI to interact with a locally running Ollama instance.

Commands:
  - list: list models (local or running)
  - run:  send prompt (or file input) to a model and print response
"""
import argparse
import json
import sys
from typing import Optional
import requests
from pathlib import Path

DEFAULT_BASE = 'http://localhost:11434'

def handle_list(args):
    try:
        if args.local:
            resp = requests.get(f"{DEFAULT_BASE}/api/tags", timeout=5)
            resp.raise_for_status()
            data = resp.json()
            models = data.get('models', [])
            if not models:
                print('No local models found.')
                return 0
            print('Local models (downloaded tags):')
            for m in models:
                print(f" - {m.get('name')}")
        else:
            resp = requests.get(f"{DEFAULT_BASE}/api/ps", timeout=5)
            resp.raise_for_status()
            data = resp.json()
            models = data.get('models', [])
            if not models:
                print('No running models currently loaded in memory.')
                return 0
            print('Running models (in-memory):')
            for m in models:
                print(f" - {m.get('name')} (model={m.get('model')}, size={m.get('size')})")
        return 0
    except requests.exceptions.ConnectionError:
        print(f"Error: Could not connect to Ollama at {DEFAULT_BASE}. Is Ollama running?", file=sys.stderr)
        return 2
    except requests.exceptions.HTTPError as e:
        print('HTTP error while listing models:', e, file=sys.stderr)
        return 3
    except Exception as e:
        print('Unexpected error:', e, file=sys.stderr)
        return 4

def handle_run(args):
    model = args.model
    if args.file:
        try:
            prompt = Path(args.file).read_text(encoding='utf-8')
        except Exception as e:
            print(f"Error reading file {args.file}: {e}", file=sys.stderr)
            return 2
    elif args.prompt:
        prompt = args.prompt
    else:
        try:
            prompt = input('Enter prompt: ').strip()
        except (KeyboardInterrupt, EOFError):
            print('\nInput cancelled.')
            return 1

    if not model:
        print('Error: --model is required for run command', file=sys.stderr)
        return 2

    payload = {
        'model': model,
        'prompt': prompt,
        'stream': False
    }
    try:
        # Choose endpoint: /api/generate (default) or /api/chat
        endpoint = f"{DEFAULT_BASE}/api/generate"
        if args.chat:
            payload = {
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False
            }
            endpoint = f"{DEFAULT_BASE}/api/chat"
        resp = requests.post(endpoint, json=payload, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        response_text = (
            data.get('response') or
            (data.get('message', {}).get('content') if data.get('message') else None) or
            None
        )
        if response_text:
            print(response_text)
        else:
            print(json.dumps(data, indent=2))
        return 0
    except requests.exceptions.ConnectionError:
        print(f"Error: Could not connect to Ollama at {DEFAULT_BASE}. Is Ollama running?", file=sys.stderr)
        return 2
    except requests.exceptions.HTTPError as e:
        print('HTTP error while generating:', e, file=sys.stderr)
        print(resp.text, file=sys.stderr)
        return 3
    except Exception as e:
        print('Unexpected error:', e, file=sys.stderr)
        return 4

def main(argv=None):
    parser = argparse.ArgumentParser(description='Ollama CLI (enhanced)')
    sub = parser.add_subparsers(dest='cmd', required=True)

    p_list = sub.add_parser('list', help='List models')
    group = p_list.add_mutually_exclusive_group()
    group.add_argument('--local', action='store_true', help='List local/downloaded model tags')
    group.add_argument('--running', action='store_true', help='List running models')

    p_run = sub.add_parser('run', help='Run a prompt against a model')
    p_run.add_argument('--model', '-m', required=True, help='Model name (e.g. llama3:latest)')
    p_run.add_argument('prompt', nargs='?', help='Prompt text (if omitted, interactive input is used)')
    p_run.add_argument('--file', '-f', help='Path to a text file with prompt content')
    p_run.add_argument('--chat', action='store_true', help='Use /api/chat endpoint instead of /api/generate')

    args = parser.parse_args(argv)
    if args.cmd == 'list':
        return handle_list(args)
    elif args.cmd == 'run':
        return handle_run(args)
    else:
        parser.print_help()
        return 1

if __name__ == '__main__':
    raise SystemExit(main())
