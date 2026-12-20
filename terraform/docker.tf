
resource "aws_security_group" "docker" {
  name        = "docker-sg"
  description = "SSH vanaf mijn IP, HTTP voor iedereen"
  vpc_id      = data.aws_vpc.default.id

  ingress {
    description = "SSH vanaf de controller"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.my_ip_cidr]
  }

  ingress {
    description = "HTTP voor de website"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description     = "node_exporter voor monitoring1"
    from_port       = 9100
    to_port         = 9100
    protocol        = "tcp"
    security_groups = [aws_security_group.monitoring.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_instance" "docker" {
  for_each               = toset(["docker-test", "docker-prod"])
  ami                    = data.aws_ami.debian13.id
  instance_type          = var.instance_type
  key_name               = aws_key_pair.aws_lab.key_name
  vpc_security_group_ids = [aws_security_group.docker.id]

  tags = {
    Name = each.key
  }
}
