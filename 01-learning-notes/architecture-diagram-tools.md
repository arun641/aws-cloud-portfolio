# Architecture Diagramming & System Design Resources

Curated list of top-rated open-source tools and reference repositories for building visual AWS/Cloud architecture diagrams and learning system design.

---

## 1. Architecture Diagram-as-Code & Visual Tools

| Tool / Repo | Best For |
|---|---|
| [excalidraw/excalidraw](https://github.com/excalidraw/excalidraw) | Clean whiteboard-style architecture visuals with AWS/cloud shape libraries |
| [mermaid-js/mermaid](https://github.com/mermaid-js/mermaid) | Text-based diagrams that render natively inside GitHub `README.md` files |
| [mingrammer/diagrams](https://github.com/mingrammer/diagrams) | Python Diagram-as-Code with official AWS, Azure, GCP & Kubernetes icons |
| [d2lang/d2](https://github.com/d2lang/d2) | Declarative diagram scripting language for clean software/cloud architectures |
| [plantuml/plantuml](https://github.com/plantuml/plantuml) | C4 models and AWS icon stdlib diagrams for CI/CD documentation |
| [jgraph/drawio](https://github.com/jgraph/drawio) | Full AWS/Azure/GCP icon sets; `.drawio.svg` stays editable in Git |
| [patrickchugh/terravision](https://github.com/patrickchugh/terravision) | Generates visual AWS diagrams directly from Terraform (`.tf`) code |
| [awslabs/diagram-as-code](https://github.com/awslabs/diagram-as-code) | Official AWS Labs CLI tool for AWS-guideline diagrams from YAML/CloudFormation |

---

## 2. AWS & System Design Reference Repositories

| Repository | Why It's Valuable |
|---|---|
| [donnemartin/system-design-primer](https://github.com/donnemartin/system-design-primer) | Scalability, caching, load balancing, databases, and trade-off analysis |
| [ByteByteGoHq/system-design-101](https://github.com/ByteByteGoHq/system-design-101) | Visual-first explanations of distributed systems and cloud patterns |
| [bregman-arie/devops-exercises](https://github.com/bregman-arie/devops-exercises) | 2,600+ exercises across AWS, Linux, Kubernetes, Terraform, Docker & CI/CD |
| [karanpratapsingh/system-design](https://github.com/karanpratapsingh/system-design) | Structured system design course (microservices, queues, real-world architectures) |
| [open-guides/og-aws](https://github.com/open-guides/og-aws) | Practical production AWS service guide and real-world gotchas |
| [aws-samples](https://github.com/aws-samples) | Official AWS reference implementations (`aws-cdk-examples`, `aws-serverless-workshops`) |

---

## Portfolio Strategy
- **Labs (`02-hands-on-labs/`):** Use **Mermaid** diagrams inside each lab's Markdown so GitHub renders them automatically.
- **Projects (`03-projects/`):** Use **Terraform** + **`mingrammer/diagrams`** (Python) to generate official AWS-icon PNG architecture diagrams alongside Infrastructure as Code.
