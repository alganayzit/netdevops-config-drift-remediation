FROM alpine:3.19

RUN apk add --no-cache openssh frr bash && \
    ssh-keygen -A && \
    adduser -D -s /bin/bash admin && \
    addgroup admin frr && \
    addgroup admin frrvty && \
    echo "admin:admin123" | chpasswd && \
    sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config && \
    sed -i 's/#PasswordAuthentication yes/PasswordAuthentication yes/' /etc/ssh/sshd_config && \
    sed -i 's/ospfd=no/ospfd=yes/' /etc/frr/daemons && \
    chown -R frr:frr /etc/frr

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 22
CMD ["/entrypoint.sh"]
