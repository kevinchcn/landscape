# 简单的基础设施示例 - 阿里云
# 这个文件使用Unix换行符，可以直接上传使用

# 创建VPC
resource "alicloud_vpc" "main" {
  name       = "main-vpc"
  cidr_block = "10.1.0.0/21"
}

# 创建虚拟交换机
resource "alicloud_vswitch" "main" {
  name              = "main-vswitch"
  vpc_id            = alicloud_vpc.main.id
  cidr_block        = "10.1.1.0/24"
  availability_zone = "cn-beijing-a"
}

# 创建安全组
resource "alicloud_security_group" "default" {
  name   = "default-sg"
  vpc_id = alicloud_vpc.main.id
}

# 创建ECS实例
resource "alicloud_instance" "web" {
  instance_name        = "web-server"
  instance_type        = "ecs.n4.small"
  availability_zone    = "cn-beijing-a"
  vswitch_id           = alicloud_vswitch.main.id
  security_groups      = [alicloud_security_group.default.id]
  image_id             = "ubuntu_20_04_x64_20G_alibase_20210928.vhd"
  system_disk_category = "cloud_efficiency"
  
  tags = {
    Role    = "web"
    Project = "demo"
  }
}

# 创建负载均衡
resource "alicloud_slb" "web" {
  name       = "web-slb"
  vswitch_id = alicloud_vswitch.main.id
  address_type = "intranet"
  
  tags = {
    Project = "demo"
  }
}

# 创建RDS数据库实例
resource "alicloud_db_instance" "main" {
  instance_name        = "main-db"
  instance_type        = "rds.mysql.s2.large"
  engine               = "MySQL"
  engine_version       = "5.7"
  instance_storage     = 20
  vswitch_id           = alicloud_vswitch.main.id
  security_ips         = ["10.1.1.0/24"]
  
  tags = {
    Project = "demo"
  }
}

# 创建Redis缓存
resource "alicloud_kvstore_instance" "cache" {
  instance_name    = "cache-redis"
  instance_class   = "redis.master.small.default"
  engine_version   = "5.0"
  vswitch_id       = alicloud_vswitch.main.id
  security_ips     = ["10.1.1.0/24"]
  
  tags = {
    Project = "demo"
  }
}

# 创建OSS存储桶
resource "alicloud_oss_bucket" "storage" {
  bucket = "demo-app-storage-2024"
  acl    = "private"
  
  tags = {
    Project = "demo"
  }
}