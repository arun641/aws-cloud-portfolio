"""Generate an ALB + Auto Scaling Group + Bastion-Free SSM Architecture Diagram."""

from diagrams import Cluster, Diagram, Edge
from diagrams.aws.compute import AutoScaling, EC2
from diagrams.aws.management import Cloudwatch, SystemsManager
from diagrams.aws.network import ALB, Route53, VPC
from diagrams.aws.security import IAM, WAF
from diagrams.onprem.client import User, Users

with Diagram(
    "Module 2: Scalable Compute (ALB + ASG + Bastion-Free SSM)",
    filename="alb_asg_ssm_architecture",
    outformat="png",
    show=False,
    direction="LR",
):
    users = Users("Internet Users\n(HTTPS 443)")
    admin = User("DevOps / Admin\n(No SSH / No Port 22)")

    dns = Route53("Route 53\n(DNS)")
    waf = WAF("AWS WAF\n(L7 Protection)")
    iam = IAM("IAM Role\n(AmazonSSMManaged\nInstanceCore)")

    with Cluster("AWS Cloud (ap-south-1) — Multi-AZ VPC (10.0.0.0/16)"):
        with Cluster("Public Subnets (AZ A & AZ B)"):
            alb = ALB("Application Load Balancer\n(L7 Routing + Health Checks)")

        with Cluster("Auto Scaling Group (Min: 2 | Desired: 2 | Max: 6)"):
            with Cluster("Private Subnet A (ap-south-1a)"):
                ec2_a = EC2("App EC2 A\n(No Public IP)")
            with Cluster("Private Subnet B (ap-south-1b)"):
                ec2_b = EC2("App EC2 B\n(No Public IP)")

        asg = AutoScaling("Auto Scaling\nPolicy")
        cw = Cloudwatch("CloudWatch Alarms\n(CPU > 50% / Req Count)")

        ssm = SystemsManager("AWS SSM\nSession Manager")
        ssm_ep = VPC("SSM VPC Endpoints\n(ssm, ssmmessages, ec2messages)")

    users >> Edge(label="DNS") >> dns >> waf >> Edge(label="HTTPS 443") >> alb
    alb >> Edge(label="HTTP Target Group") >> ec2_a
    alb >> Edge(label="HTTP Target Group") >> ec2_b

    ec2_a >> Edge(style="dotted", label="Metrics") >> cw
    ec2_b >> Edge(style="dotted", label="Metrics") >> cw
    cw >> Edge(label="Trigger") >> asg
    asg >> Edge(style="dashed", label="Scale Out/In") >> ec2_a
    asg >> Edge(style="dashed", label="Scale Out/In") >> ec2_b

    admin >> Edge(label="IAM Auth (HTTPS)") >> ssm >> ssm_ep
    ssm_ep >> Edge(label="Private Session") >> ec2_a
    ssm_ep >> Edge(label="Private Session") >> ec2_b
    iam >> Edge(style="dotted", label="Instance Profile") >> ec2_a
