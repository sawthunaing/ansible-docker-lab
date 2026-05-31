FROM ubuntu:22.04

# Don't let apt ask interactive questions during the build
ENV DEBIAN_FRONTEND=noninteractive

# openssh-server  -> so Ansible can connect over SSH
# python3         -> Ansible modules need Python on the managed node (the 'ping' module checks this)
# sudo            -> so the ansible user can become root (apt/service tasks)
RUN apt-get update && \
    apt-get install -y openssh-server python3 sudo && \
    rm -rf /var/lib/apt/lists/*

# Create an 'ansible' login user (password: ansible) with passwordless sudo
RUN useradd -m -s /bin/bash ansible && \
    echo 'ansible:ansible' | chpasswd && \
    echo 'ansible ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/ansible && \
    chmod 0440 /etc/sudoers.d/ansible

# Prepare sshd: runtime dir, host keys, allow password login
RUN mkdir -p /run/sshd && \
    ssh-keygen -A && \
    sed -i 's/^#\?PasswordAuthentication.*/PasswordAuthentication yes/' /etc/ssh/sshd_config

EXPOSE 22

# Run the SSH daemon in the foreground (keeps the container alive)
CMD ["/usr/sbin/sshd", "-D"]
