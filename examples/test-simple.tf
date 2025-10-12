# 简单测试配置
resource "alicloud_vpc" "test_vpc" {
  name       = "test-vpc"
  cidr_block = "10.1.0.0/21"
}

resource "alicloud_vswitch" "test_vswitch" {
  name              = "test-vswitch"
  vpc_id            = alicloud_vpc.test_vpc.id
  cidr_block        = "10.1.1.0/24"
  availability_zone = "cn-beijing-a"
}

resource "alicloud_instance" "test_ecs" {
  instance_name = "test-ecs"
  instance_type = "ecs.n4.small"
  vswitch_id    = alicloud_vswitch.test_vswitch.id
}

resource "alicloud_slb" "test_slb" {
  name       = "test-slb"
  vswitch_id = alicloud_vswitch.test_vswitch.id
}