# TérangaOS — configuration bash
# Personnalisation : modifiez ce fichier puis exécutez : source ~/.bashrc

case $- in
    *i*) ;;
      *) return;;
esac

HISTCONTROL=ignoreboth
shopt -s histappend
HISTSIZE=1000
HISTFILESIZE=2000
shopt -s checkwinsize

if [ -x /usr/bin/dircolors ]; then
    test -r ~/.dircolors && eval "$(dircolors -b ~/.dircolors)" || eval "$(dircolors -b)"
    alias ls='ls --color=auto'
    alias grep='grep --color=auto'
fi

PS1='\[\033[01;32m\]\u@\h\[\033[00m\]:\[\033[01;34m\]\w\[\033[00m\]\$ '

alias ll='ls -la --color=auto'
alias la='ls -A'
alias l='ls -CF'
alias update='sudo apt update && sudo apt upgrade -y'
command -v ollama >/dev/null && alias ai='ollama run llama3.1'
alias docs='glow -p /etc/terangaos/docs/guide_fr.md 2>/dev/null || less /etc/terangaos/docs/guide_fr.md'
alias neofetch=fastfetch

[ -f /etc/profile.d/terangaos-ai.sh ] && . /etc/profile.d/terangaos-ai.sh
