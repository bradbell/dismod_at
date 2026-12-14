# SPDX-License-Identifier: AGPL-3.0-or-later
# SPDX-FileCopyrightText: University of Washington <https://www.washington.edu>
# SPDX-FileContributor: 2014-26 Bradley M. Bell
# ----------------------------------------------------------------------------
r'''
{xrst_begin user_diff_constraint.py}

Fitting with Constraints on Differences in Age and Time
#######################################################

Purpose
*******
This example sets a lower bound on the rate difference prior that
forces the rates to increase with age and time.

Rates
*****
The rates in this example are iota, rho, chi, and omega
(pini is zero for this example).

Integrand Table
***************
The integrands for this example are:
{xrst_literal ,
    BEGIN_INTEGRAND_TABLE, END_INTEGRAND_TABLE
}

Node Table
**********
::

               world
                 |
            north_america
             /           \
    united_states       canada

Age and Time Tables
*******************
{xrst_literal ,
    BEGIN_AGE_TIME_TABLES, END_AGE_TIME_TABLES
}


Data Table
**********
Each of the integrands is measured once at each of the
(age, time) pairs in the age-time grid.
The measured value is 0.05.
It is modeled as having Gaussian noise with standard deviation 0.01.
If it were not for the priors,
the rates estimated by the fit would be constant and equal to 0.05.

Priors
******

Grid
====
The age grid for both the parent rates and
:ref:`model_variables@Random Effects, u@Child Rate Effects` has two points
(the first and last age point in the age table).
The time grid for the rates is similar.

Parent Value
============
The parent value prior is uniform with
lower limit 0.01, upper limit 1.0, and mean 0.1
(the :ref:`prior_table@mean@uniform` only affects the starting point
for the optimization).

Parent Difference
=================
The parent difference prior is gaussian with
lower limit 0.01, upper limit 1.0, mean 0.01, and standard deviation 0.01.
If it were not for the lower limit and mean of the difference priors,
the rates estimated by the fit would be constant and equal to 0.05.


Child
=====
The child rate effect value and difference priors age Gaussian
with mean 0.0 with standard 0.01.

Lagrange Multipliers
********************
The upper and lower limits in the parent rate value priors are
not active constants. Hence their Lagrange multipliers are zero.
There is not forward difference for last age and time grid points.
Hence the corresponding Lagrange multipliers are zero.
The lower limit for the other parent rate difference priors
are active constants.  Hence their Lagrange multipliers are less then zero
(the objective would decrease if the lower limit decreased).
{xrst_literal ,
    BEGIN_LAGRANGE, END_LAGRANGE
}


Optimal Difference
******************
This differences in the optimal solution are equal to the lower limit 0.01
{xrst_literal ,
    BEGIN_CHECK_DIFFERENCE, END_CHECK_DIFFERENCE
}


Source Code
***********
{xrst_literal
    BEGIN PYTHON
    END PYTHON
}

{xrst_end user_diff_constraint.py}
'''
# ---------------------------------------------------------------------------
# BEGIN PYTHON
import sys
import os
import copy
test_program  = 'example/user/diff_constraint.py'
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
# change into the build/example/user directory
if not os.path.exists('build/example/user') :
    os.makedirs('build/example/user')
os.chdir('build/example/user')
# ------------------------------------------------------------------------
# Note that the a, t values are not used for this example
def example_db (file_name) :
    # note that the a, t values are not used for this case
    def fun_rate_child(a, t) :
        return ('prior_gauss_zero',   'prior_gauss_zero',  'prior_gauss_zero')
    def fun_rate_parent(a, t) :
        return ('prior_value_parent', 'prior_diff_parent', 'prior_diff_parent')
    # ----------------------------------------------------------------------
    #
    # BEGIN_AGE_TIME_TABLES
    age_list    = [    0.0,   50.0,   100.0 ]
    time_list   = [ 1995.0, 2005.0,  2015.0 ]
    # END_AGE_TIME_TABLES
    #
    # BEGIN_INTEGRAND_TABLE
    integrand_table = [
        { 'name':'Sincidence' },  # measures iota
        { 'name':'remission' },   # measures rho
        { 'name':'mtexcess' },    # measures chi
        { 'name':'mtother' }      # measures omega
    ]
    # END_INTEGRAND_TABLE
    #
    node_table = [
        { 'name':'world',         'parent':'' },
        { 'name':'north_america', 'parent':'world' },
        { 'name':'united_states', 'parent':'north_america' },
        { 'name':'canada',        'parent':'north_america' }
    ]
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
    # nslist_dict:
    nslist_dict = dict()
    # ----------------------------------------------------------------------
    # data table: same order as list of integrands
    data_table = list()
    # values that are the same for all data rows
    row = {
        'node':        'world',
        'subgroup':    'world',
        'density':     'gaussian',
        'meas_value':  0.05,
        'meas_std':    0.01,
        'weight':      '',
        'hold_out':     False,
    }
    # values that change between rows: (one data point for each integrand)
    for integrand_id in range( len(integrand_table) ) :
        rate_id           = integrand_id
        integrand         = integrand_table[integrand_id]['name']
        row['integrand']  = integrand
        for age in age_list :
            for time in time_list :
                row['age_lower']  = age
                row['age_upper']  = age
                row['time_lower'] = time
                row['time_upper'] = time
                data_table.append( copy.copy(row) )
    #
    # ----------------------------------------------------------------------
    # prior_table
    prior_table = [
        { # prior_gauss_zero
            'name':     'prior_gauss_zero',
            'density':  'gaussian',
            'mean':     0.0,
            'std':      0.01,
        },{ # prior_value_parent
            'name':     'prior_value_parent',
            'density':  'uniform',
            'lower':    0.01,
            'upper':    1.00,
            'mean':     0.1,
        },{ # prior_diff_parent
            'name':     'prior_diff_parent',
            'density':  'gaussian',
            'lower':    0.01,
            'upper':    1.0,
            'mean':     0.01,
            'std':      0.01,
        }
    ]
    # ----------------------------------------------------------------------
    # smooth table
    middle_age_id  = 1
    middle_time_id = 1
    last_age_id    = 2
    last_time_id   = 2
    smooth_table = [
        {    # smooth_rate_child
            'name':                     'smooth_rate_child',
            'age_id':                   [ 0, last_age_id ],
            'time_id':                  [ 0, last_time_id ],
            'fun':                      fun_rate_child
        },{ # smooth_rate_parent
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
            'child_smooth':  'smooth_rate_child',
        },{
            'name':          'rho',
            'parent_smooth': 'smooth_rate_parent',
            'child_smooth':  'smooth_rate_child',
        },{
            'name':          'chi',
            'parent_smooth': 'smooth_rate_parent',
            'child_smooth':  'smooth_rate_child',
        },{
            'name':          'omega',
            'parent_smooth': 'smooth_rate_parent',
            'child_smooth':  'smooth_rate_child',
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

        { 'name':'derivative_test_random', 'value':'second-order' },
        { 'name':'max_num_iter_random',    'value':'100'          },
        { 'name':'print_level_random',     'value':'0'            },
        { 'name':'tolerance_random',       'value':'1e-10'        }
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
dismod_at.system_command_prc([ program, file_name, 'fit', 'both' ])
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
middle_age_id  = 1
middle_time_id = 1
last_age_id    = 2
last_time_id   = 2
parent_node_id = 0
n_rate         = 5
tol            = 1e-8
for rate_id in range(n_rate) :
    rate_value = dict()
    count      = 0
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
            # BEGIN_LAGRANGE
            assert fit_var_table[var_id]['lagrange_value'] == 0.0
            if age_id == last_age_id :
                assert fit_var_table[var_id]['lagrange_dage'] == 0.0
            else :
                assert fit_var_table[var_id]['lagrange_dage'] < 0.0
            if time_id == last_time_id :
                assert fit_var_table[var_id]['lagrange_dtime'] == 0.0
            else :
                assert fit_var_table[var_id]['lagrange_dtime'] < 0.0
            # END_LAGRANGE

            count += 1
    if rate_id == 0 :
        # no pini variables because its parent and child smoothings are null
        assert count == 0
    else :
        # other rates
        assert count == 4
        #
        # BEGIN_CHECK_DIFFERENCE
        diff  = rate_value[last_age_id][0] - rate_value[0][0]
        assert abs(diff / 0.01 - 1.0) < 1e-7
        #
        diff  = rate_value[0][last_time_id] - rate_value[0][0]
        assert abs(diff / 0.01 - 1.0) < 1e-7
        #
        diff  = rate_value[last_age_id][0] - rate_value[0][0]
        assert abs(diff / 0.01 - 1.0) < 1e-7
        #
        diff  = rate_value[last_age_id][last_time_id] \
              - rate_value[last_age_id][0]
        assert abs(diff / 0.01 - 1.0) < 1e-7
        # END_CHECK_DIFFERENCE
# -----------------------------------------------------------------------------
print('diff_constraint.py: OK')
# -----------------------------------------------------------------------------
# END PYTHON
