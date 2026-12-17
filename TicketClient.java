import java.net.URI;
import java.net.http.*;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.nio.file.*;

class TicketClient {
    public static void main(String[] args) throws Exception {
        var client = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(3)).build();
        for (String line : Files.readAllLines(Path.of("batch.txt"),StandardCharsets.UTF_8)) {
            String safe = line.replaceAll("[\\p{Cntrl}]", " ").replace("\\","\\\\").replace("\"","\\\"");
            var req = HttpRequest.newBuilder(URI.create("http://127.0.0.1:8000/route"))
                .timeout(Duration.ofSeconds(5)).header("Content-Type","application/json")
                .POST(HttpRequest.BodyPublishers.ofString("{\"text\":\"" + safe + "\"}")).build();
            var res = client.send(req,HttpResponse.BodyHandlers.ofString());
            if (res.statusCode()!=200) throw new Exception("HTTP " + res.statusCode());
            System.out.println(res.body());
        }
    }
}
