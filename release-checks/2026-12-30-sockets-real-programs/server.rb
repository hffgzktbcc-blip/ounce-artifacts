require "socket"
server = TCPServer.new("127.0.0.1", 0)
port = server.addr[1]
t = Thread.new { 3.times { c = server.accept; c.puts c.gets.reverse.strip; c.close } }
3.times do |i|
  s = TCPSocket.new("127.0.0.1", port)
  s.puts "olleh #{i}"
  puts s.gets
  s.close
end
t.join
