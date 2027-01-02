# TérangaOS — configuration zsh
# Personnalisation : changez ZSH_THEME ci-dessous (ex. robbyrussell, af-magic, bira)
# ou mettez ZSH_THEME="" pour un prompt minimal. Puis : source ~/.zshrc
export EDITOR=nano

if [ -f "$HOME/.oh-my-zsh/oh-my-zsh.sh" ]; then
    export ZSH="$HOME/.oh-my-zsh"
    ZSH_THEME="robbyrussell"
    plugins=(git docker)
    [ -d "$ZSH/custom/plugins/zsh-autosuggestions" ] && plugins+=(zsh-autosuggestions)
    [ -d "$ZSH/custom/plugins/zsh-syntax-highlighting" ] && plugins+=(zsh-syntax-highlighting)
    source "$ZSH/oh-my-zsh.sh"
else
    autoload -Uz compinit && compinit
    PROMPT='%F{green}%n@%m%f:%F{blue}%~%f%# '
fi

alias neofetch=fastfetch

[ -f /etc/profile.d/terangaos-ai.sh ] && source /etc/profile.d/terangaos-ai.sh

alias ll='ls -la --color=auto'
alias ls='ls --color=auto'
alias update='sudo apt update && sudo apt upgrade -y'
command -v ollama >/dev/null && alias ai='ollama run llama3.1'
alias docs='glow -p /etc/terangaos/docs/guide_fr.md 2>/dev/null || less /etc/terangaos/docs/guide_fr.md'
