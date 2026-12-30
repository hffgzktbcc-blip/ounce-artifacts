cd /tmp
cat > Echo.java <<'J'
import java.net.*;
import java.io.*;
public class Echo {
    public static void main(String[] args) throws Exception {
        try (var server = new ServerSocket(0, 8, InetAddress.getByName("127.0.0.1"))) {
            var t = new Thread(() -> {
                try (var c = server.accept()) {
                    var in = new BufferedReader(new InputStreamReader(c.getInputStream()));
                    c.getOutputStream().write(("java heard " + in.readLine() + "\n").getBytes());
                } catch (IOException e) { throw new UncheckedIOException(e); }
            });
            t.start();
            try (var s = new Socket("127.0.0.1", server.getLocalPort())) {
                s.getOutputStream().write("you\n".getBytes());
                System.out.println(new BufferedReader(new InputStreamReader(s.getInputStream())).readLine());
            }
            t.join();
        }
    }
}
J
/usr/lib/jvm/java-21-openjdk/bin/java Echo.java
