import socket
import sys

def main():
    """
    Main client function to send commands to the MCP server.
    """
    if len(sys.argv) < 2:
        print("Usage: python3 mcp_client.py <command> [args...]")
        print("Commands:")
        print("  check <host> <port>          - Check if a port is open")
        print("  dns <type> <domain>          - Perform a DNS lookup (e.g., A, MX, CNAME)")
        sys.exit(1)

    host = '127.0.0.1'  # The server's IP address
    port = 65432        # The server's port

    try:
        # Create a socket and connect to the server
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((host, port))
            
            # Join arguments into a single command string
            command = " ".join(sys.argv[1:])
            
            # Send the command
            s.sendall(command.encode('utf-8'))
            
            # Receive the response
            response = s.recv(4096).decode('utf-8')
            
            print("--- MCP Server Response ---")
            print(response)
            print("-------------------------")

    except ConnectionRefusedError:
        print("Error: Connection refused. Is the MCP server running?")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()