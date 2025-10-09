# 兼容性更好的 Terraform 示例
# 使用简单的语法确保解析成功

resource "alicloud_vpc" "main" {
  name       = "main-vpc"
  cidr_block = "10.1.0.0/21"
}

resource "alicloud_vswitch" "main" {
  name              = "main-vswitch"
  vpc_id            = alicloud_vpc.main.id
  cidr_block        = "10.1.1.0/24"
  availability_zone = "cn-beijing-a"
}

resource "alicloud_security_group" "default" {
  name   = "default-sg"
  vpc_id = alicloud_vpc.main.id
}

resource "alicloud_instance" "web" {
  instance_name = "web-server"
  instance_type = "ecs.n4.small"
  vswitch_id    = alicloud_vswitch.main.id
  security_groups = [alicloud_security_group.default.id]
}

resource "alicloud_slb" "web" {
  name       = "web-slb"
  vswitch_id = alicloud_vswitch.main.id
}

resource "alicloud_db_instance" "main" {
  instance_name    = "main-db"
  instance_type    = "rds.mysql.s2.large"
  engine           = "MySQL"
  engine_version   = "5.7"
  instance_storage = 20
  vswitch_id       = alicloud_vswitch.main.id
}