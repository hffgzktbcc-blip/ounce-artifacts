const http = require('http');
const server = http.createServer((q, r) => r.end('node answers ' + q.url));
server.listen(0, () => {
  const port = server.address().port;
  let left = 5;
  for (let i = 0; i < 5; i++) {
    http.get({ host: '127.0.0.1', port, path: '/' + i }, (res) => {
      let body = '';
      res.on('data', (d) => (body += d));
      res.on('end', () => {
        console.log(body);
        if (--left === 0) server.close(() => console.log('closed'));
      });
    });
  }
});
