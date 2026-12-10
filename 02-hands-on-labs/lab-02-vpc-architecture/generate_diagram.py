"""Generate a Production Multi-AZ AWS VPC Architecture Diagram using mingrammer/diagrams."""

from diagrams import Cluster, Diagram, Edge
from diagrams.aws.compute import EC2
from diagrams.aws.database import RDS
from diagrams.aws.network import ALB, InternetGateway, NATGateway, RouteTable, VPC
from diagrams.aws.security import WAF
from diagrams.aws.storage import S3
from diagrams.onprem.client import Users

with Diagram(
    "Production Multi-AZ VPC Architecture (ap-south-1)",
    filename="vpc_multi_az_architecture",
    outformat="png",
    show=False,
    direction="TB",
):
    users = Users("Internet Users")
    waf = WAF("AWS WAF")

    with Cluster("AWS Cloud (ap-south-1) — VPC 10.0.0.0/16"):
        igw = InternetGateway("Internet Gateway (IGW)")
        s3_endpoint = VPC("S3 Gateway Endpoint")
        s3 = S3("Amazon S3\n(Private Backbone)")

        with Cluster("Public Tier — Route: 0.0.0.0/0 -> IGW"):
            alb = ALB("Application Load Balancer\n(Multi-AZ)")

        with Cluster("Availability Zone A (ap-south-1a)"):
            with Cluster("Public Subnet A (10.0.1.0/24)"):
                nat_a = NATGateway("NAT Gateway A")
            with Cluster("Private App Subnet A (10.0.11.0/24)"):
                app_a = EC2("App Server A\n(No Public IP)")
            with Cluster("Private DB Subnet A (10.0.21.0/24)"):
                db_primary = RDS("RDS Primary")

        with Cluster("Availability Zone B (ap-south-1b)"):
            with Cluster("Public Subnet B (10.0.2.0/24)"):
                nat_b = NATGateway("NAT Gateway B")
            with Cluster("Private App Subnet B (10.0.12.0/24)"):
                app_b = EC2("App Server B\n(No Public IP)")
            with Cluster("Private DB Subnet B (10.0.22.0/24)"):
                db_standby = RDS("RDS Standby\n(Sync Replication)")

        rt_private = RouteTable("Private Route Table\n0.0.0.0/0 -> NAT GW\nS3 -> Gateway Endpoint")

    users >> Edge(label="HTTPS (443)") >> waf >> igw >> alb
    alb >> Edge(label="Target Group") >> app_a
    alb >> Edge(label="Target Group") >> app_b

    app_a >> db_primary
    app_b >> db_primary
    db_primary >> Edge(label="Sync", style="dashed") >> db_standby

    app_a >> Edge(style="dotted", label="Egress") >> rt_private
    app_b >> Edge(style="dotted", label="Egress") >> rt_private
    rt_private >> nat_a >> igw
    rt_private >> nat_b >> igw
    rt_private >> s3_endpoint >> s3
