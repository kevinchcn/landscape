# 最小化基础设施示例
# 只包含必要资源，用于快速测试

resource "alicloud_vpc" "demo" {
  name       = "demo-vpc"
  cidr_block = "10.1.0.0/21"
}

resource "alicloud_vswitch" "demo" {
  name              = "demo-vswitch"
  vpc_id            = alicloud_vpc.demo.id
  cidr_block        = "10.1.1.0/24"
  availability_zone = "cn-beijing-a"
}

resource "alicloud_instance" "demo" {
  instance_name = "demo-server"
  instance_type = "ecs.n4.small"
  vswitch_id    = alicloud_vswitch.demo.id
}