# SPDX-License-Identifier: AGPL-3.0-or-later
# SPDX-FileCopyrightText: University of Washington <https://www.washington.edu>
# SPDX-FileContributor: 2014-26 Bradley M. Bell
# ----------------------------------------------------------------------------
import sys
import os
import copy
test_program  = 'test/user/pull_16.py'
check_program = sys.argv[0].replace('\\', '/')
if check_program != test_program  or len(sys.argv) != 1 :
    usage  = 'python3 ' + test_program + '\n'
    usage += 'where python3 is the python 3 program on your system\n'
    usage += 'and working directory is the dismod_at distribution directory\n'
    sys.exit(usage)
print(test_program)
#
# import dismod_at
local_dir = os.getcwd() + '/python'
if( os.path.isdir( local_dir + '/dismod_at' ) ) :
    sys.path.insert(0, local_dir)
import dismod_at
#
# change into the build/test/user directory
if not os.path.exists('build/test/user') :
    os.makedirs('build/test/user')
os.chdir('build/test/user')
#
# diff_prior_mean
diff_prior_mean = 0.05
# ------------------------------------------------------------------------
# Note that the a, t values are not used for this example
def example_db (file_name) :
    # note that the a, t values are not used for this case
    def fun_rate_parent(a, t) :
        return ('prior_value_parent', 'prior_diff_parent', 'prior_diff_parent')
    # ----------------------------------------------------------------------
    # age table
    age_list    = [    0.0,   50.0,   100.0 ]
    #
    # time table
    time_list   = [ 1995.0, 2005.0,  2015.0 ]
    #
    # node table:
    node_table = [
        { 'name':'world',         'parent':'' },
    ]
    #
    # integrand table
    integrand_table = list()
    #
    # weight table:
    weight_table = list()
    #
    # covariate table: no covariates
    covariate_table = list()
    #
    # mulcov table
    mulcov_table = list()
    #
    # avgint table: empty
    avgint_table = list()
    #
    # nslist_dict
    nslist_dict = dict()
    #
    # data_table
    data_table = list()
    #
    # ----------------------------------------------------------------------
    # prior_table
    prior_table = [
        {   # prior_value_parent
            'name':     'prior_value_parent',
            'density':  'uniform',
            'lower':    0.01,
            'upper':    1.00,
            'mean':     0.1,
        },{ # prior_diff_parent
            'name':     'prior_diff_parent',
            'density':  'gaussian',
            'mean':     diff_prior_mean,
            'std':      0.001,
        }
    ]
    # ----------------------------------------------------------------------
    # smooth table
    last_age_id    = 2
    last_time_id   = 2
    smooth_table = [
        {   # smooth_rate_parent
            'name':                     'smooth_rate_parent',
            'age_id':                   [ 0, last_age_id ],
            'time_id':                  [ 0, last_time_id ],
            'fun':                       fun_rate_parent
        }
    ]
    # ----------------------------------------------------------------------
    # rate table
    rate_table = [
        {
            'name':          'iota',
            'parent_smooth': 'smooth_rate_parent',
        },{
            'name':          'rho',
            'parent_smooth': 'smooth_rate_parent',
        },{
            'name':          'chi',
            'parent_smooth': 'smooth_rate_parent',
        },{
            'name':          'omega',
            'parent_smooth': 'smooth_rate_parent',
        }
    ]
    # ----------------------------------------------------------------------
    # option_table
    option_table = [
        { 'name':'parent_node_name',       'value':'world'        },
        { 'name':'ode_step_size',          'value':'10.0'         },
        { 'name':'random_seed',            'value':'0'            },
        { 'name':'rate_case',              'value':'iota_pos_rho_pos' },

        { 'name':'quasi_fixed',            'value':'true'         },
        { 'name':'derivative_test_fixed',  'value':'first-order'  },
        { 'name':'max_num_iter_fixed',     'value':'100'          },
        { 'name':'print_level_fixed',      'value':'0'            },
        { 'name':'tolerance_fixed',        'value':'1e-10'        },
    ]
    # ----------------------------------------------------------------------
    # subgroup_table
    subgroup_table = [ { 'subgroup':'world', 'group':'world' } ]
    # ----------------------------------------------------------------------
    # create database
    dismod_at.create_database(
        file_name,
        age_list,
        time_list,
        integrand_table,
        node_table,
        subgroup_table,
        weight_table,
        covariate_table,
        avgint_table,
        data_table,
        prior_table,
        smooth_table,
        nslist_dict,
        rate_table,
        mulcov_table,
        option_table
    )
    # ----------------------------------------------------------------------
# ===========================================================================
file_name = 'example.db'
example_db(file_name)
#
program  = '../../devel/dismod_at'
dismod_at.system_command_prc([ program, file_name, 'init' ])
dismod_at.system_command_prc([ program, file_name, 'fit', 'fixed' ])
# -----------------------------------------------------------------------
# connect to database
connection      = dismod_at.create_connection(
    file_name, new = False, readonly = True
)
# -----------------------------------------------------------------------
# get parent rate variable values
var_table     = dismod_at.get_table_dict(connection, 'var')
fit_var_table = dismod_at.get_table_dict(connection, 'fit_var')
connection.close()
#
last_age_id    = 2
last_time_id   = 2
parent_node_id = 0
n_rate         = 5
for rate_id in range(n_rate) :
    rate_value = dict()
    for var_id in range( len(var_table) ) :
        row   = var_table[var_id]
        match = row['var_type'] == 'rate'
        match = match and row['rate_id'] == rate_id
        match = match and row['node_id'] == parent_node_id
        if match :
            age_id  = row['age_id']
            time_id = row['time_id']
            if age_id not in rate_value :
                rate_value[age_id] = dict()
            rate_value[age_id][time_id] = \
                fit_var_table[var_id]['fit_var_value']
            #
    if rate_id != 0 :
        # no pini variables because its parent and child smoothings are null
        #
        diff  = rate_value[last_age_id][0] - rate_value[0][0]
        assert abs( diff / diff_prior_mean - 1.0) < 1e-10
# -----------------------------------------------------------------------------
print('pull_16.py: OK')
