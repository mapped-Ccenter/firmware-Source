Top Level (object)
^^^^^^^^^^^^^^^^^^
.. table::
   :width: 100%
   :widths: 30 25 45

   ======== ======= ===========
   Name     Type    Description
   ======== ======= ===========
   request  object             
   response object             
   tx_id    integer            
   ======== ======= ===========

response (object)
^^^^^^^^^^^^^^^^^
.. table::
   :width: 100%
   :widths: 30 25 45

   =========================== ================ ======================================================================================================================================================================
   Name                        Type             Description                                                                                                                                                           
   =========================== ================ ======================================================================================================================================================================
   authentication_md5_password string                                                                                                                                                                                 
   authentication_sasl_final   string                                                                                                                                                                                 
   code                        string                                                                                                                                                                                 
   command_completed           string                                                                                                                                                                                 
   copy_data_out               object           CopyData message from CopyOut mode                                                                                                                                    
   copy_in_response            object           Backend/server response accepting CopyIn mode                                                                                                                         
   copy_out_response           object           Backend/server response accepting CopyOut mode                                                                                                                        
   data_rows                   integer                                                                                                                                                                                
   data_size                   integer                                                                                                                                                                                
   field_count                 integer                                                                                                                                                                                
   file                        string                                                                                                                                                                                 
   line                        string                                                                                                                                                                                 
   message                     string           The PostgreSQL message type seen on the wire. Or the primary human-readable error/notice PostgreSQL message present in an ErrorResponse message                       
   parameter_status            array of objects                                                                                                                                                                       
   position                    string           String, representing a decimal ASCII integer, related to an error cursor position as an index to original PostgreSQL query string, as seen in an ErrorResponse message
   process_id                  integer          The process id of the backend process, as seen in BackendKeyData messages                                                                                             
   routine                     string                                                                                                                                                                                 
   row_description_malformed   boolean          True when the field count declared in a RowDescription message disagreed with the message body delimited by its length field                                          
   secret_key                  integer                                                                                                                                                                                
   severity_localizable        string                                                                                                                                                                                 
   severity_non_localizable    string                                                                                                                                                                                 
   ssl_accepted                boolean                                                                                                                                                                                
   where                       string           'where' field in an ErrorResponse PostgreSQL message, indicating the context in which the error occurred                                                              
   =========================== ================ ======================================================================================================================================================================

response.parameter_status (array of objects)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
.. table::
   :width: 100%
   :widths: 30 25 45

   =========================== ====== ===========
   Name                        Type   Description
   =========================== ====== ===========
   application_name            string            
   client_encoding             string            
   date_style                  string            
   integer_datetimes           string            
   interval_style              string            
   is_superuser                string            
   server_encoding             string            
   server_version              string            
   session_authorization       string            
   standard_conforming_strings string            
   time_zone                   string            
   =========================== ====== ===========

response.copy_out_response (object)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
.. table::
   :width: 100%
   :widths: 30 25 45

   ========= ======= ==============================================================================
   Name      Type    Description                                                                   
   ========= ======= ==============================================================================
   columns   integer Number of columns that will be copied in the CopyData message                 
   malformed boolean True in case the message body format on the wire disagreed with specifications
   ========= ======= ==============================================================================

response.copy_in_response (object)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
.. table::
   :width: 100%
   :widths: 30 25 45

   ========= ======= ==============================================================================
   Name      Type    Description                                                                   
   ========= ======= ==============================================================================
   columns   integer Number of columns that will be copied in the CopyData message                 
   malformed boolean True in case the message body format on the wire disagreed with specifications
   ========= ======= ==============================================================================

response.copy_data_out (object)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
.. table::
   :width: 100%
   :widths: 30 25 45

   ========= ======= ===================================================
   Name      Type    Description                                        
   ========= ======= ===================================================
   data_size integer Accumulated data size of all CopyData messages sent
   row_count integer Number of rows sent in CopyData messages           
   ========= ======= ===================================================

request (object)
^^^^^^^^^^^^^^^^
.. table::
   :width: 100%
   :widths: 30 25 45

   ============================= ======= ====================================================================================
   Name                          Type    Description                                                                         
   ============================= ======= ====================================================================================
   copy_data_in                  object  CopyData message from CopyIn mode                                                   
   message                       string                                                                                      
   password                      string                                                                                      
   password_redacted             boolean Indicates if a password message was received but not logged due to Suricata settings
   process_id                    integer The process id of the target backend, as seen in CancelRequests messages            
   protocol_version              string                                                                                      
   sasl_authentication_mechanism string                                                                                      
   sasl_param                    string                                                                                      
   sasl_response                 string                                                                                      
   secret_key                    integer                                                                                     
   simple_query                  string                                                                                      
   startup_parameters            object                                                                                      
   ============================= ======= ====================================================================================

request.startup_parameters (object)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
.. table::
   :width: 100%
   :widths: 30 25 45

   =================== ================ ===========
   Name                Type             Description
   =================== ================ ===========
   optional_parameters array of objects            
   user                string                      
   =================== ================ ===========

request.startup_parameters.optional_parameters (array of objects)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
.. table::
   :width: 100%
   :widths: 30 25 45

   ================== ====== ===========
   Name               Type   Description
   ================== ====== ===========
   application_name   string            
   client_encoding    string            
   database           string            
   datestyle          string            
   extra_float_digits string            
   options            string            
   replication        string            
   ================== ====== ===========

request.copy_data_in (object)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
.. table::
   :width: 100%
   :widths: 30 25 45

   ========= ======= ===============================================================================================
   Name      Type    Description                                                                                    
   ========= ======= ===============================================================================================
   data_size integer Accumulated data size of all CopyData messages sent                                            
   msg_count integer How many CopyData messages were sent (does not necessarily match number of rows from the query)
   ========= ======= ===============================================================================================

