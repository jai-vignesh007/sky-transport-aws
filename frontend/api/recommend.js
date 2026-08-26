export default async (req, res) => {
  const response = await fetch('https://t8cba9rtnh.execute-api.us-east-1.amazonaws.com/prod/recommend', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(req.body)
  });
  const data = await response.json();
  res.status(response.status).json(data);
};
