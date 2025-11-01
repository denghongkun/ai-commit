#!/usr/bin/env python3
"""
AI Commit Message Generator Core Module - Optimized for llama3.2:1b
"""

import os
import subprocess
import requests
import click
import re
from colorama import Fore, Style, init
import time

# Initialize colorama for cross-platform colored output
init(autoreset=True)

class AICommitGenerator:
    def __init__(self, ollama_host="http://localhost:11434"):
        self.model = "llama3.2:1b"  # 固定使用最小模型
        self.ollama_host = ollama_host
        
    def check_ollama_health(self):
        """Check if Ollama and the model are available"""
        try:
            response = requests.get(f"{self.ollama_host}/api/tags", timeout=10)
            if response.status_code == 200:
                models = response.json().get('models', [])
                model_names = [model.get('name', '') for model in models]
                if self.model in model_names:
                    return True, f"{self.model} is available"
                else:
                    return False, f"{self.model} not found. Run: ollama pull {self.model}"
            return False, "Ollama not responding"
        except requests.exceptions.RequestException as e:
            return False, f"Cannot connect to Ollama: {e}"
    
    def wait_for_model_ready(self, max_wait=60):
        """Wait for the model to be ready"""
        click.echo(f"{Fore.BLUE}⏳ Loading {self.model}...{Style.RESET_ALL}")
        
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            try:
                test_response = requests.post(
                    f"{self.ollama_host}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": "test",
                        "stream": False,
                        "options": {"num_predict": 5}
                    },
                    timeout=10
                )
                
                if test_response.status_code == 200:
                    click.echo(f"{Fore.GREEN}✅ {self.model} is ready!{Style.RESET_ALL}")
                    return True
                    
            except:
                pass
            
            time.sleep(2)
        
        click.echo(f"{Fore.YELLOW}⚠️  Using fallback mode (AI not ready){Style.RESET_ALL}")
        return False
    
    def get_git_diff(self):
        """Get staged changes from git repository"""
        try:
            # Using git command directly for more reliable diff output
            result = subprocess.run(
                ['git', 'diff', '--staged', '--no-color'],
                capture_output=True,
                text=True,
                encoding='utf-8',  # 明确指定编码
                check=True
            )
            
            if result.returncode == 0:
                diff_content = result.stdout.strip()
                if not diff_content:
                    click.echo(f"{Fore.YELLOW}No staged changes found. Please use 'git add' to stage your changes first.{Style.RESET_ALL}")
                    return None
                return diff_content
            else:
                click.echo(f"{Fore.RED}Error getting git diff: {result.stderr}{Style.RESET_ALL}")
                return None
                
        except subprocess.CalledProcessError as e:
            click.echo(f"{Fore.RED}Error getting git diff: {e}{Style.RESET_ALL}")
            return None
        except FileNotFoundError:
            click.echo(f"{Fore.RED}Git is not installed or not found in PATH.{Style.RESET_ALL}")
            return None
        except Exception as e:
            click.echo(f"{Fore.RED}Unexpected error getting git diff: {e}{Style.RESET_ALL}")
            return None
    
    def generate_commit_message(self, diff_content):
        """Generate commit message using AI"""
        # 简洁高效的提示词
        prompt = f"""Create a git commit message for these changes using Conventional Commits format.

Requirements:
- Start with: feat:/fix:/docs:/style:/refactor:/test:/chore:
- First line max 50 characters
- Be specific about the changes

Examples:
- feat: add user authentication
- fix: resolve calculation error  
- docs: update API documentation

Code changes:
{diff_content}

Commit message (feat/fix/docs/etc):"""
        
        try:
            response = requests.post(
                f"{self.ollama_host}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.1,
                        "top_p": 0.7,
                        "num_predict": 60,
                        "num_thread": 4
                    }
                },
                timeout=30  # 短超时，小模型应该很快
            )
            
            if response.status_code == 200:
                result = response.json()
                message = result.get("response", "").strip()
                
                # 简单清理
                lines = message.split('\n')
                cleaned_lines = []
                
                for line in lines:
                    line = line.strip()
                    if line and not any(keyword in line.lower() for keyword in 
                                      ['here is', 'commit message', 'alternatively']):
                        if line.startswith('"') and line.endswith('"'):
                            line = line[1:-1]
                        cleaned_lines.append(line)
                
                message = '\n'.join(cleaned_lines).strip()
                
                if message and len(message) > 5:
                    return message
                
            # AI失败时使用回退
            return self._generate_fallback_message(diff_content)
                
        except:
            # 任何错误都使用回退
            return self._generate_fallback_message(diff_content)
    
    def _generate_fallback_message(self, diff_content):
        """Generate basic commit message when AI fails"""
        lines = diff_content.split('\n')
        file_changes = []
        
        for line in lines:
            if line.startswith('+++ b/'):
                file_path = line[6:]
                if file_path and file_path not in file_changes:
                    file_changes.append(file_path)
        
        if file_changes:
            files_str = ', '.join(file_changes[:2])
            if len(file_changes) > 2:
                files_str += f" and {len(file_changes)-2} more"
            
            # 简单推断类型
            if any(f.endswith('.py') for f in file_changes):
                return f"feat: update {files_str}"
            elif any(f.endswith('.md') for f in file_changes):
                return f"docs: update {files_str}"
            else:
                return f"chore: update {files_str}"
        else:
            return "chore: code changes"
    
    def validate_commit_message(self, message):
        """Basic validation of commit message format"""
        if not message:
            return False, "Commit message is empty"
        return True, message
    
    def execute_commit(self, commit_message):
        """Execute the git commit command"""
        try:
            subprocess.run(
                ['git', 'commit', '-m', commit_message],
                check=True
            )
            return True
        except subprocess.CalledProcessError as e:
            click.echo(f"{Fore.RED}Error executing git commit: {e}{Style.RESET_ALL}")
            return False

@click.command()
@click.option('--dry-run', is_flag=True, help='Generate commit message without actually committing')
def main(dry_run):
    """AI Commit Message Generator - Fast version using llama3.2:1b"""
    
    click.echo(f"{Fore.CYAN}🤖 AI Commit Message Generator{Style.RESET_ALL}")
    click.echo(f"{Fore.CYAN}Model: llama3.2:1b (fast){Style.RESET_ALL}")
    
    # Initialize generator
    generator = AICommitGenerator()
    
    # Check Ollama health
    click.echo(f"{Fore.BLUE}🔍 Checking Ollama...{Style.RESET_ALL}")
    is_healthy, health_msg = generator.check_ollama_health()
    
    if not is_healthy:
        click.echo(f"{Fore.RED}{health_msg}{Style.RESET_ALL}")
        return
    
    # Wait for model (快速检查)
    model_ready = generator.wait_for_model_ready()
    
    # Check git repository
    if not os.path.exists('.git'):
        click.echo(f"{Fore.RED}Error: Not a git repository.{Style.RESET_ALL}")
        return
    
    # Get git diff
    click.echo(f"{Fore.BLUE}📝 Analyzing changes...{Style.RESET_ALL}")
    diff_content = generator.get_git_diff()
    
    if not diff_content:
        return
    
    # Generate commit message
    click.echo(f"{Fore.BLUE}🧠 Generating message...{Style.RESET_ALL}")
    commit_message = generator.generate_commit_message(diff_content)
    
    if not commit_message:
        click.echo(f"{Fore.RED}❌ Failed to generate message.{Style.RESET_ALL}")
        return
    
    # Display the message
    click.echo(f"\n{Fore.GREEN}✅ Commit message:{Style.RESET_ALL}")
    click.echo(f"{Fore.WHITE}{commit_message}{Style.RESET_ALL}")
    
    if dry_run:
        click.echo(f"\n{Fore.YELLOW}Dry run: No commit was created.{Style.RESET_ALL}")
        return
    
    # Ask for confirmation
    click.echo(f"\n{Fore.YELLOW}Choose an option:{Style.RESET_ALL}")
    click.echo(f"{Fore.WHITE}[Y] Confirm and commit{Style.RESET_ALL}")
    click.echo(f"{Fore.WHITE}[e] Edit message{Style.RESET_ALL}")
    click.echo(f"{Fore.WHITE}[n] Cancel{Style.RESET_ALL}")
    
    choice = click.prompt("Your choice", type=click.Choice(['Y', 'e', 'n', 'y', 'E', 'N']), default='Y')
    
    if choice.lower() == 'y':
        if generator.execute_commit(commit_message):
            click.echo(f"{Fore.GREEN}✅ Committed!{Style.RESET_ALL}")
    elif choice.lower() == 'e':
        edited_message = click.edit(commit_message)
        if edited_message and edited_message.strip():
            if generator.execute_commit(edited_message.strip()):
                click.echo(f"{Fore.GREEN}✅ Committed with edits!{Style.RESET_ALL}")
        else:
            click.echo(f"{Fore.YELLOW}Cancelled.{Style.RESET_ALL}")
    else:
        click.echo(f"{Fore.YELLOW}Cancelled.{Style.RESET_ALL}")

if __name__ == "__main__":
    main()