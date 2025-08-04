# ☁️ Cloud Expense Notifier

A minimal AWS-based project that tracks your daily AWS usage and notifies you via email with a dashboard link.

---

## 📁 Folder Structure

```
📦 root/
├── index.html               # Frontend static site
├── expenseNotifier.py       # Lambda function: Fetch AWS cost & send email
└── expenseHistory.py        # Lambda function: Serve cost history via API
```

---

## ⚙️ Features

- 🧾 Daily cost fetched from AWS Cost Explorer
- 📧 Sends email summary via SNS (with dashboard link)
- 🗃️ Data stored in DynamoDB (`DailyCostUsage` table)
- 🌐 S3 static website shows daily usage history
- 🕒 Automated via EventBridge (runs daily)

---

## 🧩 Architecture

The system has two major components:

### 1. Daily AWS Cost Fetch & Email Notification
- **EventBridge** triggers a Lambda function **once daily**.
- That Lambda:
  - Fetches **yesterday's AWS usage** via Cost Explorer.
  - Stores the breakdown in **DynamoDB**.
  - Sends an **email report** via **SNS** (with a link to view the dashboard).

### 2. Web Dashboard (Static Website)
- A static **HTML page** is hosted on **S3**.
- It fetches expense history from:
  - **API Gateway** → connected to a second Lambda function.
  - This Lambda reads data from **DynamoDB** and returns it via API Gateway as JSON.
- The site displays a simple, clean **table report** of daily usage and costs.

> 💡 No frontend frameworks used — plain HTML/CSS/JS.

---

## 🚀 Deployment Instructions

1. **Upload Static Site**
   - Upload `index.html` to an S3 bucket.
   - Enable static website hosting on the bucket.
   - Set public read access or use CloudFront (optional).

2. **DynamoDB**
   - Create a table named `DailyCostUsage`
   - Partition key: `date` (String)

3. **Lambda Functions**
   - Create two functions:
     - `expenseNotifier.py`: Scheduled daily using EventBridge
     - `expenseHistory.py`: Connected to API Gateway for frontend

4. **SNS Setup**
   - Create a topic (e.g., `CloudExpenseEmailTopic`)
   - Subscribe your email
   - Use the ARN in `expenseNotifier.py`

5. **EventBridge**
   - Create a rule with CRON `cron(30 4 * * ? *)` for 10:00 AM IST
   - Target: Lambda (`expenseNotifier.py`)

6. **API Gateway**
   - Create a GET endpoint that triggers `expenseHistory.py`
   - Enable CORS
   - Use this API in your frontend JS (fetch logic)

---

## 🧪 Testing

- Manually test `expenseNotifier.py` from Lambda console to trigger an email.
- Verify data is stored in DynamoDB.
- Open the S3 URL and check if expense table loads correctly.

---

