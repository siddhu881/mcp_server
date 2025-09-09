import socket
import dns.resolver

# --- Core Network Functions ---

def check_port(host, port):
    """
    Checks if a TCP port is open on a given host.
    Returns a string indicating the result.
    """
    try:
        # Create a new socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # Set a timeout to avoid waiting forever
        sock.settimeout(2)
        # Try to connect
        result = sock.connect_ex((host, port))
        sock.close()
        
        if result == 0:
            return f"✅ Port {port} on {host} is OPEN."
        else:
            return f"❌ Port {port} on {host} is CLOSED."
    except socket.gaierror:
        return f"Error: Hostname '{host}' could not be resolved."
    except Exception as e:
        return f"An error occurred: {e}"

def dns_lookup(domain, record_type):
    """
    Performs a DNS lookup for a given domain and record type.
    Supported types: A, AAAA, CNAME, MX, TXT.
    """
    supported_types = ['A', 'AAAA', 'CNAME', 'MX', 'TXT']
    if record_type.upper() not in supported_types:
        return f"Error: Unsupported record type '{record_type}'. Supported types are: {supported_types}"

    try:
        answers = dns.resolver.resolve(domain, record_type.upper())
        results = [f"➡️ {r.to_text()}" for r in answers]
        
        return "\n".join(results) if results else "No records found."
    except dns.resolver.NoAnswer:
        return f"No {record_type.upper()} records found for {domain}."
    except dns.resolver.NXDOMAIN:
        return f"Error: The domain '{domain}' does not exist."
    except Exception as e:
        return f"An error occurred: {e}"

# --- Server Logic ---

def handle_client(connection):
    """
    Handles a single client connection.
    """
    try:
        print(f"New connection from {connection.getpeername()}")
        while True:
            # Receive data from the client (up to 1024 bytes)
            data = connection.recv(1024)
            if not data:
                break # Client closed the connection

            command = data.decode('utf-8').strip()
            print(f"Received command: {command}")
            
            parts = command.split()
            action = parts[0].upper()
            response = "Error: Invalid command."

            if action == "CHECK" and len(parts) == 3:
                host, port = parts[1], int(parts[2])
                response = check_port(host, port)
            
            elif action == "DNS" and len(parts) == 3:
                record_type, domain = parts[1], parts[2]
                response = dns_lookup(domain, record_type)

            # Send the response back to the client
            connection.sendall(response.encode('utf-8'))
    
    except Exception as e:
        print(f"Error handling client: {e}")
    finally:
        print(f"Closing connection from {connection.getpeername()}")
        connection.close()

def main():
    """
    Main function to start the MCP server.
    """
    host = '127.0.0.1' # Listen on localhost
    port = 65432       # Port to listen on

    # Create a listening socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((host, port))
        s.listen()
        print(f"MCP Server listening on {host}:{port}")
        
        while True:
            # Wait for a client to connect
            conn, addr = s.accept()
            # Handle the client in a new connection
            handle_client(conn)

if __name__ == "__main__":
    main()