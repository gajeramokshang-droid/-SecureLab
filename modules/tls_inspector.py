"""
TLS Inspector Module
Analyzes TLS/SSL certificates and connection details
"""

import ssl
import socket
from datetime import datetime
from typing import Dict, Any


class TLSInspector:
    """Inspect TLS/SSL certificates and connection information"""
    
    def __init__(self, timeout: int = 10):
        self.timeout = timeout
    
    def inspect_tls(self, hostname: str, port: int = 443) -> Dict[str, Any]:
        """
        Inspect TLS certificate and connection details for a hostname
        
        Args:
            hostname: Domain name to inspect
            port: Port number (default 443 for HTTPS)
            
        Returns:
            Dictionary containing TLS inspection results
        """
        result = {
            'hostname': hostname,
            'port': port,
            'timestamp': datetime.utcnow().isoformat(),
            'success': False
        }
        
        try:
            # Create SSL context with default settings
            context = ssl.create_default_context()
            
            # Get IP address
            ip_address = socket.gethostbyname(hostname)
            result['ip_address'] = ip_address
            
            # Create socket connection
            with socket.create_connection((hostname, port), timeout=self.timeout) as sock:
                # Wrap socket with SSL
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    # Get certificate
                    cert = ssock.getpeercert()
                    
                    # Get cipher suite
                    cipher = ssock.cipher()
                    result['cipher_suite'] = {
                        'name': cipher[0] if cipher else None,
                        'protocol': cipher[1] if cipher else None,
                        'bits': cipher[2] if cipher else None
                    }
                    
                    # Get TLS version
                    result['tls_version'] = ssock.version()
                    
                    # Parse certificate information
                    result['certificate'] = self._parse_certificate(cert)
                    
                    # Check if certificate is valid
                    result['certificate_valid'] = self._check_validity(cert)
                    
                    result['success'] = True
                    
        except socket.gaierror as e:
            result['error'] = f"DNS resolution failed: {str(e)}"
        except socket.timeout:
            result['error'] = f"Connection timeout after {self.timeout} seconds"
        except ssl.SSLError as e:
            result['error'] = f"SSL error: {str(e)}"
        except ConnectionRefusedError:
            result['error'] = f"Connection refused on port {port}"
        except Exception as e:
            result['error'] = f"Unexpected error: {str(e)}"
        
        return result
    
    def _parse_certificate(self, cert: Dict) -> Dict[str, Any]:
        """Parse certificate details"""
        parsed = {}
        
        # Subject information
        subject = dict(x[0] for x in cert.get('subject', ()))
        parsed['subject'] = {
            'common_name': subject.get('commonName', 'N/A'),
            'organization': subject.get('organizationName', 'N/A'),
            'organizational_unit': subject.get('organizationalUnitName', 'N/A'),
            'country': subject.get('countryName', 'N/A'),
            'state': subject.get('stateOrProvinceName', 'N/A'),
            'locality': subject.get('localityName', 'N/A')
        }
        
        # Issuer information
        issuer = dict(x[0] for x in cert.get('issuer', ()))
        parsed['issuer'] = {
            'common_name': issuer.get('commonName', 'N/A'),
            'organization': issuer.get('organizationName', 'N/A'),
            'country': issuer.get('countryName', 'N/A')
        }
        
        # Validity period
        parsed['validity'] = {
            'not_before': cert.get('notBefore', 'N/A'),
            'not_after': cert.get('notAfter', 'N/A')
        }
        
        # Serial number
        parsed['serial_number'] = cert.get('serialNumber', 'N/A')
        
        # Version
        parsed['version'] = cert.get('version', 'N/A')
        
        # Subject Alternative Names (SANs)
        san = cert.get('subjectAltName', ())
        parsed['subject_alt_names'] = [name for _, name in san if _ == 'DNS']
        
        return parsed
    
    def _check_validity(self, cert: Dict) -> Dict[str, Any]:
        """Check if certificate is currently valid"""
        validity = {
            'is_valid': False,
            'not_before': None,
            'not_after': None,
            'days_until_expiry': None,
            'status': 'Unknown'
        }
        
        try:
            # Parse dates
            not_before_str = cert.get('notBefore')
            not_after_str = cert.get('notAfter')
            
            if not_before_str and not_after_str:
                # SSL date format: 'Jan  1 00:00:00 2024 GMT'
                not_before = datetime.strptime(not_before_str, '%b %d %H:%M:%S %Y %Z')
                not_after = datetime.strptime(not_after_str, '%b %d %H:%M:%S %Y %Z')
                now = datetime.utcnow()
                
                validity['not_before'] = not_before.isoformat()
                validity['not_after'] = not_after.isoformat()
                
                # Check validity
                if now < not_before:
                    validity['status'] = 'Not yet valid'
                    validity['is_valid'] = False
                elif now > not_after:
                    validity['status'] = 'Expired'
                    validity['is_valid'] = False
                    validity['days_until_expiry'] = (not_after - now).days
                else:
                    validity['status'] = 'Valid'
                    validity['is_valid'] = True
                    validity['days_until_expiry'] = (not_after - now).days
                    
        except Exception as e:
            validity['error'] = str(e)
        
        return validity
    
    def get_supported_protocols(self, hostname: str, port: int = 443) -> Dict[str, bool]:
        """
        Test which TLS versions are supported by the server.
        
        Args:
            hostname: Domain name to test
            port: Port number (default 443)
            
        Returns:
            Dictionary of protocol names and their support status
        """
        tls_versions = {
            'TLSv1.0': ssl.TLSVersion.TLSv1,
            'TLSv1.1': ssl.TLSVersion.TLSv1_1,
            'TLSv1.2': ssl.TLSVersion.TLSv1_2,
        }
        
        # Add TLS 1.3 if available on this platform
        if hasattr(ssl.TLSVersion, 'TLSv1_3'):
            tls_versions['TLSv1.3'] = ssl.TLSVersion.TLSv1_3
        
        results = {}
        
        for version_name, min_version in tls_versions.items():
            try:
                context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
                context.check_hostname = False
                context.verify_mode = ssl.CERT_NONE
                context.minimum_version = min_version
                context.maximum_version = min_version
                
                with socket.create_connection((hostname, port), timeout=5) as sock:
                    with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                        results[version_name] = True
            except Exception:
                results[version_name] = False
        
        return results
